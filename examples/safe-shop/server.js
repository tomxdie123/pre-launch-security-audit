const crypto = require("crypto");
const { promisify } = require("util");
const express = require("express");
const cors = require("cors");
const helmet = require("helmet");
const { rateLimit, ipKeyGenerator } = require("express-rate-limit");
const jwt = require("jsonwebtoken");
const { Pool } = require("pg");

const settings = {};
for (const name of ["DATABASE_URL", "JWT_SECRET", "WEBHOOK_SECRET", "APP_ORIGIN"]) {
  if (!process.env[name]) throw new Error(`Missing environment variable: ${name}`);
  settings[name] = process.env[name];
}
if (settings.JWT_SECRET.length < 32) throw new Error("JWT_SECRET must be at least 32 characters");

const app = express();
// How many proxies (load balancer, CDN) sit in front. Wrong, and all visitors share one rate limit.
app.set("trust proxy", Number(process.env.PROXY_COUNT || 0));
const db = new Pool({ connectionString: settings.DATABASE_URL, ssl: { rejectUnauthorized: true } });
// Without a listener, one dropped idle connection would stop the server.
db.on("error", (err) => console.error("Database connection lost:", err.code));
const scrypt = promisify(crypto.scrypt);

app.use(helmet());
app.use(cors({ origin: settings.APP_ORIGIN }));
app.use(express.static("public"));

// Works on Express 4 and 5: a failed request must never stop the server.
const route = (handler) => (req, res, next) => Promise.resolve().then(() => handler(req, res, next)).catch(next);

// One server only. With several, or on serverless hosting, give rateLimit a shared store.
const limit = (perMinute, keyGenerator) =>
  rateLimit({ windowMs: 60_000, limit: perMinute, ...(keyGenerator && { keyGenerator }) });
const emailKey = (req) => (typeof req.body?.email === "string" ? req.body.email.toLowerCase() : ipKeyGenerator(req.ip));

async function hashPassword(password, salt = crypto.randomBytes(16)) {
  const key = await scrypt(password, salt, 64);
  return `${salt.toString("hex")}:${key.toString("hex")}`;
}

async function passwordMatches(password, stored) {
  const [salt, key] = stored.split(":");
  const candidate = (await hashPassword(password, Buffer.from(salt, "hex"))).split(":")[1];
  return crypto.timingSafeEqual(Buffer.from(candidate), Buffer.from(key));
}
// Compared against when the email is unknown, so both cases take the same time.
const noSuchUser = hashPassword(crypto.randomBytes(16).toString("hex"));

function readCredentials(body) {
  const { email, password } = body || {};
  if (typeof email !== "string" || !/^[^\s@]+@[^\s@]+$/.test(email) || email.length > 254) return null;
  if (typeof password !== "string" || password.length < 12 || password.length > 128) return null;
  return { email: email.toLowerCase(), password };
}

const positiveInt = (value, max) => (Number.isInteger(value) && value > 0 && value <= max ? value : null);
const MAX_ID = 2_147_483_647;

const auth = route(async (req, res, next) => {
  res.set("Cache-Control", "private, no-store");
  let claims;
  try {
    const token = (req.get("authorization") || "").replace(/^Bearer /, "");
    claims = jwt.verify(token, settings.JWT_SECRET, { algorithms: ["HS256"] });
  } catch {
    return res.status(401).json({ error: "Please log in" });
  }
  // Role and session version come from the database, so changes apply at once.
  const { rows } = await db.query("select id, role, session_version from users where id = $1", [claims.id]);
  if (!rows[0] || rows[0].session_version !== claims.v) return res.status(401).json({ error: "Please log in" });
  req.user = rows[0];
  next();
});

const adminOnly = (req, res, next) =>
  req.user.role === "admin" ? next() : res.status(403).json({ error: "Not allowed" });

// Registered before express.json(): the signature covers the raw body.
app.post("/webhooks/payment", express.raw({ type: "*/*", limit: "100kb" }), route(async (req, res) => {
  const body = Buffer.isBuffer(req.body) ? req.body : Buffer.alloc(0);
  const expected = crypto.createHmac("sha256", settings.WEBHOOK_SECRET).update(body).digest("hex");
  const given = req.get("x-signature") || "";
  if (!/^[0-9a-f]{64}$/.test(given) || !crypto.timingSafeEqual(Buffer.from(given), Buffer.from(expected)))
    return res.sendStatus(401);
  const event = JSON.parse(body);
  // Setting paid twice changes nothing, so a repeated event is harmless.
  if (event.type === "payment.succeeded") {
    const { rows } = await db.query(
      "update orders set paid = true where id = $1 and total_cents = $2 returning id",
      [event.orderId, event.amountCents]
    );
    if (!rows[0]) console.error("Payment does not match an order, check by hand:", Number(event.orderId));
  }
  res.sendStatus(200);
}));

app.use(express.json({ limit: "20kb" }));

app.post("/signup", limit(5), route(async (req, res) => {
  const input = readCredentials(req.body);
  if (!input) return res.status(400).json({ error: "Enter a valid email and a password of 12 to 128 characters" });
  await db.query("insert into users (email, password_hash) values ($1, $2) on conflict (email) do nothing", [
    input.email,
    await hashPassword(input.password),
  ]);
  // The same answer either way, so nobody can test which emails are registered.
  res.status(202).json({ message: "If this email is new, you can now log in" });
}));

app.post("/login", limit(5), limit(5, emailKey), route(async (req, res) => {
  const input = readCredentials(req.body);
  const { rows } = input
    ? await db.query("select id, password_hash, session_version from users where email = $1", [input.email])
    : { rows: [] };
  const matches = await passwordMatches(input?.password || "", rows[0]?.password_hash || (await noSuchUser));
  if (!rows[0] || !matches) return res.status(401).json({ error: "Wrong email or password" });
  const token = jwt.sign({ id: rows[0].id, v: rows[0].session_version }, settings.JWT_SECRET, { expiresIn: "1h" });
  res.set("Cache-Control", "private, no-store").json({ token });
}));

app.post("/logout", auth, route(async (req, res) => {
  await db.query("update users set session_version = session_version + 1 where id = $1", [req.user.id]);
  res.sendStatus(204);
}));

app.delete("/account", auth, route(async (req, res) => {
  // Orders stay for bookkeeping; the schema clears their user_id (on delete set null).
  await db.query("delete from users where id = $1", [req.user.id]);
  res.sendStatus(204);
}));

app.get("/orders/:id", auth, route(async (req, res) => {
  const id = positiveInt(Number(req.params.id), MAX_ID);
  const { rows } = id
    ? await db.query(
        "select id, product_id, quantity, total_cents, paid from orders where id = $1 and user_id = $2",
        [id, req.user.id]
      )
    : { rows: [] };
  if (!rows[0]) return res.status(404).json({ error: "Order not found" });
  res.json(rows[0]);
}));

app.get("/products", limit(60), route(async (req, res) => {
  const search = typeof req.query.q === "string" ? req.query.q.slice(0, 100) : "";
  const { rows } = await db.query(
    "select id, name, price_cents from products where strpos(lower(name), lower($1)) > 0 order by id limit 50",
    [search]
  );
  res.json(rows);
}));

app.post("/checkout", limit(20), auth, route(async (req, res) => {
  const productId = positiveInt(req.body?.productId, MAX_ID);
  const quantity = positiveInt(req.body?.quantity, 100);
  if (!productId || !quantity) return res.status(400).json({ error: "Choose a product and a quantity from 1 to 100" });
  // The price comes from the products table, never from the request.
  const { rows } = await db.query(
    `insert into orders (user_id, product_id, quantity, total_cents)
     select $1, id, $3::int, price_cents * $3::int from products where id = $2 returning id, total_cents`,
    [req.user.id, productId, quantity]
  );
  if (!rows[0]) return res.status(404).json({ error: "Product not found" });
  res.status(201).json(rows[0]);
}));

app.get("/admin/users", limit(60), auth, adminOnly, route(async (req, res) => {
  const { rows } = await db.query("select id, email, role from users order by id limit 100");
  res.json(rows);
}));

app.use((err, req, res, next) => {
  const reference = crypto.randomUUID();
  const status = err.status >= 400 && err.status < 500 ? err.status : 500;
  if (status === 500) console.error(reference, err.stack);
  if (res.headersSent) return next(err);
  res.status(status).json({ error: status === 500 ? "Something went wrong" : "Invalid request", reference });
});

app.listen(process.env.PORT || 3000);

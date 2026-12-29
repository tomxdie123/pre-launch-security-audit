const express = require("express");
const crypto = require("crypto");
const jwt = require("jsonwebtoken");
const cors = require("cors");
const { Pool } = require("pg");

const app = express();
const db = new Pool({
  connectionString: "postgres://shop:Tr0ub4dor-shop@db.shop.example:5432/shop",
  ssl: { rejectUnauthorized: false },
});
const JWT_SECRET = process.env.JWT_SECRET || "dev-secret";

app.use(cors({ origin: true, credentials: true }));
app.use(express.json());
app.use(express.static("public"));

const md5 = (text) => crypto.createHash("md5").update(text).digest("hex");

function auth(req, res, next) {
  try {
    req.user = jwt.verify((req.headers.authorization || "").replace("Bearer ", ""), JWT_SECRET);
    next();
  } catch (err) {
    res.status(401).json({ error: "Please log in" });
  }
}

app.post("/signup", async (req, res) => {
  console.log("signup", req.body);
  const { email, password, role } = req.body;
  const { rows } = await db.query(
    "insert into users (email, password_hash, role) values ($1, $2, $3) returning *",
    [email, md5(password), role || "user"]
  );
  res.json(rows[0]);
});

app.post("/login", async (req, res) => {
  const { rows } = await db.query("select * from users where email = $1 and password_hash = $2", [
    req.body.email,
    md5(req.body.password),
  ]);
  if (!rows[0]) return res.status(401).json({ error: "Wrong email or password" });
  res.json({ token: jwt.sign({ id: rows[0].id, role: rows[0].role }, JWT_SECRET) });
});

app.get("/orders/:id", auth, async (req, res) => {
  const { rows } = await db.query("select * from orders where id = $1", [req.params.id]);
  res.json(rows[0]);
});

app.get("/products", async (req, res) => {
  try {
    const { rows } = await db.query(`select * from products where name like '%${req.query.q}%'`);
    res.json(rows);
  } catch (err) {
    res.status(500).json({ error: err.stack });
  }
});

app.post("/checkout", auth, async (req, res) => {
  const { productId, quantity, total } = req.body;
  await db.query("insert into orders (user_id, product_id, quantity, total) values ($1, $2, $3, $4)", [
    req.user.id, productId, quantity, total,
  ]);
  res.json({ charged: total });
});

app.post("/webhooks/payment", async (req, res) => {
  await db.query("update orders set paid = true where id = $1", [req.body.orderId]);
  res.sendStatus(200);
});

// TODO: add an admin check before launch
app.get("/admin/users", async (req, res) => {
  const { rows } = await db.query("select * from users");
  res.json(rows);
});

app.listen(3000);

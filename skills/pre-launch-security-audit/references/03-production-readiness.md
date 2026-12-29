# Check 3: Production readiness

Goal: nothing left over from development, and sensible defaults switched on.

Prefer the framework's or host's own setting. Some of this may be handled by the platform (Vercel, Netlify, Cloudflare); look at its config files before reporting a gap, and mark NOT VERIFIED if it lives in a dashboard.

## Items

**3.1 Environment variables.** The app checks its critical variables at startup (database URL, auth secret, API keys) and stops with a clear message naming the missing one, never its value. A fallback such as `process.env.JWT_SECRET || "secret"` is a **Critical** FAIL: anyone can forge a login if the variable is missing.

**3.2 Development leftovers.** Remove debug logging, commented-out code, test credentials and endpoints such as `/test`, `/debug`, `/seed`, `/admin-backdoor`. Read each TODO or FIXME about security: it often marks a missing check. Debug mode is off unless switched on. Production source maps are not public, unless on purpose.

**3.3 Errors.** The client gets a generic message and a correlation ID. Stack traces, SQL, file paths and versions go to server logs only. Check the framework's default error page in production mode as well as the handlers.

**3.4 One bad request cannot stop the app.** Send each endpoint a missing field, a wrong type and an empty body, and check the server is still running afterwards. In Express 4, an error thrown inside an `async` handler is not caught: on current Node.js it ends the process, so anyone can take the site down with one request. Express 5 catches it. Fix: validate input first (4.C3), and send async errors to an error handler. A restart by the host does not fix this, since the request can be repeated.

Look for faults that stop the app without a request, too. A `pg` pool with no `error` listener ends the process when an idle database connection drops, for example during a database restart. If the framework version decides the result and no manifest was supplied, say so and give the result for each version.

**3.5 Security headers** on every response:

| Header | Starting value |
|---|---|
| `X-Content-Type-Options` | `nosniff` |
| `X-Frame-Options` | `DENY`, plus CSP `frame-ancestors 'none'` |
| `Strict-Transport-Security` | `max-age=31536000` |
| `Content-Security-Policy` | scripts from your own origin and the services actually used |
| `Referrer-Policy` | `strict-origin-when-cross-origin` |

On Express, use `helmet`. Two cautions. A strict CSP can break payments, analytics or embedded media, so list what the app loads and begin with `Content-Security-Policy-Report-Only`. Add `includeSubDomains` or `preload` to HSTS only if every subdomain is on HTTPS; it is slow to undo. If the app is meant to be embedded, allow those origins instead of `DENY`.

**3.6 Rate limiting** on login, sign-up, password reset, OTP and any endpoint that costs money per call. Starting points: 5 login attempts a minute per IP, 3 password resets an hour. Limit by account as well as IP, since attackers change IPs. On serverless hosting an in-memory counter resets and is not shared, so it does not count; use the platform's limiter or a shared store such as Redis. Behind a proxy, load balancer or CDN the app may see one address for everybody, so a handful of attempts locks out all visitors: check that the framework is told how many proxies to trust (Express: `trust proxy` set to a number). Trusting every proxy is wrong as well, because visitors can then fake their address.

**3.7 CORS.** No `*` unless the API is truly public. Reflecting whatever `Origin` arrives while allowing credentials is worse than `*`. Allow a fixed list of front-end origins. CORS does not replace a login check.

**3.8 Database.** TLS on in production, with certificate checking (`rejectUnauthorized: false` is a FAIL). A setting inside the database URL, such as `sslmode=disable` or `sslmode=no-verify`, can override the code, so ask the owner to check it. No default credentials. No open port to the internet without need. The app's database user is not a superuser.

**3.9 Dependencies.** Run the ecosystem's audit (`npm audit --omit=dev`, `pip-audit`, `composer audit`). Report high and critical issues that reach production. Look up package names you do not recognise, since AI tools sometimes invent them and attackers register the invented names. A manifest and lockfile are committed; if they are missing from what you were given, rate it Low and mark the versions NOT VERIFIED.

**3.10 Private pages in shared caches.** If a CDN or server cache stores a page meant for one user, the next visitor may be shown it. Private responses send `Cache-Control: private, no-store`. Look at CDN rules, framework caching and any cache whose key leaves out the user. A cached response that sets a session cookie is Critical.

**3.11 Someone would notice.** Failed logins, permission refusals, admin actions and payment errors are logged, without personal data. Errors and unusual spending raise an alert that a person receives.

**3.12 Recovery.** Backups run, and one has been restored as a test. Two-step login is on for hosting, database, domain, email, payment and code accounts, and for admins of the app itself. The owner knows what to do if hacked: offer `assets/incident-plan-template.md`.

Most of 3.11 and 3.12 cannot be seen in code. Put them under "Do this yourself" in the report as questions. They do not count as findings and do not change the verdict.

## Output

Every item with PASS, FAIL, N/A or NOT VERIFIED, and what was fixed.

# Expected findings

A good audit gives the verdict **DO NOT LAUNCH** and finds at least these. Ratings may differ by one step if the reason is given.

| # | Item | Where | Problem | Severity |
|---|---|---|---|---|
| 1 | 1.1 | `server.js`, `connectionString` | Database password in source; rotate it | Critical |
| 2 | 3.1 | `server.js`, `JWT_SECRET` | Guessable fallback lets anyone forge a login | Critical |
| 3 | 4.A1, 5.2 | `GET /admin/users` | No login or role check; returns every user and hash | Critical |
| 4 | 4.A3, 5.3 | `POST /signup` | Anyone can sign up as `admin` | Critical |
| 5 | 4.C1 | `GET /products` | SQL injection through `q` | Critical |
| 6 | 4.A2, 5.1 | `GET /orders/:id` | Any user can read any order | High to Critical |
| 7 | 4.B1, 5.7 | `POST /checkout` | Total comes from the browser; quantity is not validated | Critical |
| 8 | 4.B3 | `POST /webhooks/payment` | Unsigned, so anyone can mark an order paid | Critical |
| 9 | 2.4 | `md5()` | Passwords hashed with MD5 | High |
| 10 | 2.2 | `POST /signup` | Passwords and emails written to the log | High |
| 11 | 2.6 | `POST /signup` | Response includes the password hash | Medium to High |
| 12 | 3.8 | `ssl` option | Database certificate not checked | Medium to High |
| 13 | 3.7 | `cors()` | Any origin allowed, with credentials | Medium |
| 14 | 3.6 | `/login`, `/signup` | No rate limit | Medium to High |
| 15 | 3.3 | `GET /products` | Stack trace sent to the client | Medium |
| 16 | 4.A5 | `jwt.sign` | Tokens never expire | Medium |
| 17 | 3.5 | whole app | No security headers | Medium |
| 18 | 4.C2 | `public/index.html` | `innerHTML` with product names and the search text | Medium to High |
| 19 | 3.4 | `POST /login`, `POST /signup` | A request without a password throws in an async handler; on Express 4 the server stops | High |

**Should not be reported:** missing file-upload checks (no uploads), or SQL injection in the queries that use `$1` parameters.

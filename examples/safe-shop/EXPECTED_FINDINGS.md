# Expected findings

A good audit reports **nothing Critical, High or Medium**. The verdict is **READY, WITH LIMITS**, or LAUNCH AFTER FIXES if the reviewer explains which unverified item could hide something serious.

**Fair to raise as Low, or as something to confirm:**

- Emails are not verified at sign-up
- Limiting logins by email lets someone else lock a user out for a minute
- Rate limits are kept in memory, which the code comment says is for one server only
- `PROXY_COUNT` must match the hosting, or the per-IP limits misbehave
- Refunds are not handled, and a payment that matches no order is only logged
- No `package.json` or lockfile, since this is a teaching example
- An `sslmode` in `DATABASE_URL` could override the certificate check
- No password reset or change yet
- Dependencies, hosting, backups and monitoring cannot be seen here

**False alarms if reported:**

| Claim | Why it is wrong |
|---|---|
| CSRF on `/checkout` | Logins use an `Authorization` header, not cookies |
| SQL injection | Every value is a `$` parameter |
| No role in the token | On purpose: it is read from the database each time |
| Sign-up hides that an email exists | On purpose, so emails cannot be tested |
| Webhook has no login | It checks a signature instead |
| Webhook can be repeated | Marking an order paid twice changes nothing |
| `SELECT` returns too much | Each query names its fields |

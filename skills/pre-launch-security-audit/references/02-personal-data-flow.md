# Check 2: Personal data flow

Goal: know what personal data comes in, where it goes, and that it goes nowhere it shouldn't.

## Items

**2.1 Collection map.** Find each place personal data enters: forms, sign-up, OAuth profiles, uploads, webhooks, analytics, request headers. Include names, emails, phones, addresses, dates of birth, payment details, IP addresses and device identifiers. Follow each one to storage and to every place it is sent.

**2.2 Logs.** No email, phone, password, token or full request body in `console.log`, loggers, print statements or error handlers. Fix: drop the field, log a user ID instead, or use the logger's redaction setting. Redact in one shared place where you can, so new log lines are covered.

**2.3 Third parties.** For each SDK or API (analytics, error tracking, email, payments, AI), list the exact fields sent. Remove what the service does not need. Look hard at:

- error trackers that attach request bodies, headers or cookies by default
- session replay that records form fields
- AI prompts built from whole user records
- personal data in URLs, which ends up in analytics, referrers and server logs

**2.4 Passwords.** Hashed with argon2id, scrypt or bcrypt. Plain MD5, SHA-1 or SHA-256 is a FAIL, salted or not, because they are fast to guess. Never logged, emailed or returned. If a hosted provider handles login (Supabase Auth, Clerk, Auth0, Firebase), this is N/A; confirm the app keeps no copy of its own.

Moving off a weak hash: re-hash at each user's next login. Do not lock everyone out.

**2.5 Cookies and browser storage.** Session cookies have `HttpOnly`, `Secure` and `SameSite`. Personal data and long-lived tokens are not in `localStorage` or `sessionStorage`, which any injected script can read. Some hosted auth libraries keep sessions in `localStorage` by default; report that as a trade-off that raises the stakes of XSS, not as an automatic failure.

**2.6 API responses.** Endpoints return named fields, not whole database rows. Look for `select *`, `res.json(user)` and ORM objects returned directly. No password hashes, reset tokens, internal flags or other users' data. Also check data passed from server to browser components: it is in the page source even if never displayed.

**2.7 Deletion.** A user can delete their account and data, or there is a working way to ask. If it is missing, propose a flow that covers the database, uploaded files and third parties, and get approval before building it. Some records, such as invoices, may have to be kept by law; anonymise those and suggest the user confirm their obligations. This check is not legal advice.

## Output

| Data | Collected at | Stored in | Sent to | Problem | Fix |
|---|---|---|---|---|---|

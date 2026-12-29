# Check 1: Secret leaks

Goal: no credential in the code, the browser bundle, the logs or the git history.

## Start with the scanner

```bash
python scripts/scan_secrets.py /path/to/project            # current files
python scripts/scan_secrets.py /path/to/project --history  # and past commits
```

Run it from this skill's folder. If `gitleaks` is installed, run that as well; it knows more key formats. A clean scan is a starting point, not a pass: scanners miss custom tokens and secrets split across lines, so still work through the items below. If you cannot run scripts, search by hand for `key`, `secret`, `token`, `password`, `Bearer`, `://user:pass@`, `-----BEGIN`.

## Items

**1.1 No secrets in source.** No credential as a literal in code, config, comments, tests, seed files, Dockerfiles or CI files. Fix: read it from the environment on the server.

**1.2 Each key is on the right side.**

| Credential | Browser | Server |
|---|---|---|
| Supabase anon / publishable key | Yes, only if RLS is on for every exposed table | Yes |
| Supabase service_role / secret key | Never; it bypasses RLS | Yes |
| Stripe publishable key (`pk_`) | Yes | Yes |
| Stripe secret or restricted key (`sk_`, `rk_`), webhook secret (`whsec_`) | Never | Yes |
| Firebase web config `apiKey` | Yes; it identifies the project. Protection comes from Security Rules | Yes |
| Firebase / Google service account JSON | Never | Yes |
| Database URL | Never | Yes |
| OAuth client secret, JWT signing secret | Never | Yes |
| OpenAI, Anthropic, SendGrid, Twilio, AWS and similar | Never; call them through your own server | Yes |

A browser-safe key in source is not a leak. Do not report it as one; report the missing RLS or Security Rules if that is the real problem.

**1.3 No secret behind a public prefix.** Build tools copy these variables into the browser bundle: `NEXT_PUBLIC_`, `REACT_APP_`, `VITE_`, `PUBLIC_` (Astro, SvelteKit), `NUXT_PUBLIC_`, `EXPO_PUBLIC_`, `GATSBY_`. Renaming is not enough: move the call that uses the key to the server. If a build folder exists, search it too.

**1.4 Row Level Security (Supabase / PostgREST).** Look through the migrations: each table in an exposed schema needs RLS enabled **and** policies tied to the user. `using (true)` on private data is a FAIL. If there are no migrations, mark NOT VERIFIED and send the user to the policies page in their Supabase dashboard.

**1.5 Ignore rules.** `.env` and its variants are in `.gitignore`, and none is already tracked (`git ls-files | grep -i env`). Ignoring a tracked file does nothing until `git rm --cached`.

**1.6 `.env.example`.** Lists every variable the code reads, with placeholders only.

**1.7 Logs and responses.** No log line, error handler or API response prints a secret, connection string, auth header, or whole `config` / `process.env` object.

**1.8 History.** A secret committed once is still in the history after it is deleted. List each one for rotation. Tell the user directly. Do not write a note in a public README that a specific key leaked: that advertises it. Rotation comes first; history cleanup is optional and needs their approval.

## Output

One row per secret: type, location, first four characters, where it moved, and whether it must be rotated.

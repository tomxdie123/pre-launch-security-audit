# Stack guide: Supabase

Read this with checks 1, 4 and 5 when the app uses Supabase. The browser talks to the database directly, so database rules *are* the server-side check. Reading the app's own code is not enough.

Look in `supabase/migrations/`, `supabase/config.toml`, `supabase/functions/` and any `.sql` file. If the schema was built in the dashboard, mark these items NOT VERIFIED and ask the user to run the queries at the end and open **Advisors** in their dashboard.

## Items

**S1 Every exposed table has RLS on.** Tables in `public` are reachable with the public key. RLS on with no policy is safe but returns nothing. RLS off, where `anon` or `authenticated` has table permissions, is Critical if the data is private.

**S2 Policies tie rows to the user.** `using (true)` is right only for data meant to be public. `auth.role() = 'authenticated'` or `to authenticated using (true)` means *any* signed-up user, which is a FAIL on private data. Expect something like `(select auth.uid()) = user_id`.

**S3 Writes are checked too.** Go through insert, update and delete separately. An insert policy needs `with check` tied to the user, or people can create rows in someone else's name. On update, Postgres reuses `using` when `with check` is missing, so a missing one is not a flaw by itself; a looser one, such as `with check (true)`, lets a user hand a row to somebody else.

**S4 Users cannot edit privileged columns.** RLS controls rows, not columns. If users can update their own `profiles` row and it holds `role`, `credits` or `is_paid`, they can promote themselves. Fix: move those columns to a table users cannot write, or grant update on named columns only.

**S5 Views respect RLS.** A view runs with its creator's rights by default and skips RLS. Fix: `with (security_invoker = true)` on Postgres 15+. Materialized views cannot enforce RLS; keep them out of exposed schemas.

**S6 `security definer` functions check the caller.** They skip RLS, and any role, `anon` included, may be able to call them through the API. Each one in an exposed schema needs its own check on `auth.uid()`, a fixed `search_path`, and `execute` revoked from roles that do not need it. Revoke from `public` as well as `anon`, since the permission usually comes from `public`. Trigger functions are not callable this way; do not report them for it.

**S7 Roles come from data users cannot change.** Policies and code never trust `user_metadata`, which the user can edit. `app_metadata` or a protected table is fine.

**S8 Storage.** Anyone with the address can download from a public bucket, whatever the policies say, so private files need a private bucket with signed links. A broad `select` policy on `storage.objects` also lets people *list* a bucket. Upload policies tie the path to the user, for example by its first folder.

**S9 Edge Functions check who is calling.** Read the handler. `verify_jwt = false` is not a flaw by itself: signed webhooks need it, and so do functions that check newer API keys in code. It is a FAIL if nothing in the handler replaces it. With it on, the function still has to check that *this* user may do *this* thing, above all if it uses the secret key, which skips RLS.

**S10 Realtime.** Private channels have policies. Nothing sensitive goes over a public channel.

**S11 Sign-in settings.** Email confirmation is on, redirect addresses are an exact list, and sign-ups are off if the app is invitation only. Usually NOT VERIFIED.

## Queries for the owner

Read-only. Run them in the SQL editor.

```sql
-- Tables with RLS off
select schemaname, tablename from pg_tables
where schemaname = 'public' and not rowsecurity;

-- All policies, to read against S2 and S3
select tablename, policyname, cmd, roles, qual, with_check
from pg_policies where schemaname in ('public', 'storage') order by 1, 3;

-- Views that skip RLS
select c.relname from pg_class c join pg_namespace n on n.oid = c.relnamespace
where n.nspname = 'public' and c.relkind = 'v'
and not coalesce(c.reloptions::text ~ 'security_invoker=(true|on|1)', false);

-- security definer functions that a visitor without a login can call
select p.proname from pg_proc p join pg_namespace n on n.oid = p.pronamespace
where n.nspname = 'public' and p.prosecdef and p.prorettype <> 'trigger'::regtype
and has_function_privilege('anon', p.oid, 'execute');
```

## Fixing safely

Write the policies and turn RLS on in the same migration, then test as two different users and as a visitor. Turning RLS on first takes a live app down.

## Sources

[Row Level Security](https://supabase.com/docs/guides/database/postgres/row-level-security), [Database functions](https://supabase.com/docs/guides/database/functions), [Storage buckets](https://supabase.com/docs/guides/storage/buckets/fundamentals), [Securing Edge Functions](https://supabase.com/docs/guides/functions/auth), [Securing your API](https://supabase.com/docs/guides/api/securing-your-api). Last checked December 2026.

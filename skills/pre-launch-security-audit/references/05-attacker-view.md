# Check 5: Attacker's view

Goal: try to break the app from the outside in, including the parts checks 1-4 passed.

Forget how the app is meant to be used. For every endpoint ask: what if I skip a step, repeat it, reorder it, or send something the screen would never send?

Work from the code, or against a **local copy with test accounts**. Never attack a live site. For local tests create two ordinary users and, if there are roles, one admin.

## Attack paths

**5.1 Other people's data.** As user A, request user B's orders, documents, files and invoices by changing the ID in the path, query, body and GraphQL arguments. Try reading, updating **and** deleting: often only reading is guarded. Also try list, search and export endpoints without a filter.

**5.2 Getting in without a login.** Call each endpoint with no token, an expired one, a malformed one, and one signed with the wrong key. Look for default admin accounts and seed users that ship to production.

**5.3 Becoming an admin.** Call admin endpoints as a normal user. Try setting `role` at sign-up and in profile updates. Roles must come from the server's own records, not from anything the user can edit. In Supabase, `user_metadata` is editable by the user; `app_metadata` is not.

**5.4 Abuse at volume.** Mass sign-ups, spam through messages or invites, filling storage, expensive queries with a huge page size, running up AI, SMS or email bills, reusing promo codes. Also try to stop the app with a single malformed request (3.4).

**5.5 Injected content.** Put markup in every field that is displayed: usernames, bios, comments, file names, search terms. Follow it to **every** screen that shows it, especially the admin panel, emails, PDFs and CSV exports (cells starting with `=`, `+`, `-`, `@`). Put query syntax in search, filter, sort and login fields.

**5.6 Things left open.** Database admin panels, `/.env`, `/.git/`, source maps, backups, API docs meant to be internal, storage buckets that can be listed, and health endpoints that reveal versions or settings.

**5.7 Bending the business rules.** Negative or zero amounts, stacked discounts, repeated free trials, referring yourself, changing the cart after the price is fixed, skipping to the last step, refunding and keeping access, sending the same request twenty times at once. These are logic flaws, so no scanner finds them. Think about this app's own rules and what someone would gain by bending each one.

**5.8 Combinations.** Look at the Low and Medium findings together. An ID leaked in one place plus a weak check in another may add up to a Critical. Raise the rating if so.

## Order of work

Data theft and unauthorised access first, abuse and business logic second.

## Output

For each finding: what the attacker does, what they gain, how bad it is, and the fix. List the paths that held up too, so the user knows they were tried.

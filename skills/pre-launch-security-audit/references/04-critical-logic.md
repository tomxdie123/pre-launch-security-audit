# Check 4: Critical logic

Goal: the parts where a mistake costs money or accounts are right.

Use the app summary from the workflow to pick sections: **A** if anyone can log in, **B** if money moves, **C** always, **D** if the app calls an AI model, **E** if it includes smart contracts.

## A. Login and permissions

**A1 Every endpoint is guarded.** List all routes, including server actions, serverless and edge functions, GraphQL resolvers and websockets. Each one is public on purpose or checks the session on the server. A check only in the page or only in front-end routing is a FAIL.

**A2 Ownership.** Whenever a client supplies an ID, the query also filters by the logged-in user: `where id = ? and owner_id = session.user.id`. Take the user ID from the session, never from the request. This flaw (IDOR) is the most common serious one in generated code.

**A3 Mass assignment.** Updates accept a named list of fields. Spreading the request body into an update lets a user set `role`, `credits` or `is_paid`.

**A4 Password reset.** Token is random from a cryptographic source, single use, valid 15 minutes at most, tied to one user, and stored hashed. The response is the same whether or not the email exists. A reset ends other sessions.

**A5 Tokens and sessions.** Strong secret from the environment, an expiry, a fixed algorithm, and signature *verified* and not just decoded. Logout and password change make old sessions unusable: revoke server-side, or use short-lived access tokens with refresh tokens you can revoke.

**A6 OAuth.** `state` is checked, redirect addresses come from an exact list, and accounts are linked by email only if the provider says it is verified.

## B. Payments

**B1 The server sets the price.** The client sends product IDs and quantities. Price, tax, discount and total are worked out on the server from the database or the payment provider.

**B2 Quantities and discounts.** Whole numbers, above zero, with a maximum. Discounts are validated and limited on the server.

**B3 Webhooks.** Signature is verified against the **raw** body (Stripe, Razorpay and others). Handlers cope with the same event arriving twice without fulfilling twice.

**B4 Access follows confirmed payment.** Paid features unlock from a verified webhook or a server-side lookup, not from reaching `/success`. Cancellations, refunds and failed renewals remove access.

**B5 Races.** Balances, credits, stock and single-use coupons change in one atomic update or a transaction, so two requests at once cannot spend the same thing twice.

**B6 Card data** never touches your server; the provider's hosted fields or checkout handle it.

## C. Input

**C1 Injection.** SQL is parameterised. Search for string building around queries, and for the raw-query escape hatches in ORMs. Same for NoSQL operators passed in from a request and for shell commands.

**C2 XSS.** User content is escaped by default. Check each bypass: `dangerouslySetInnerHTML`, `v-html`, `innerHTML`, `{@html}`, `| safe`, Markdown rendering. Sanitise with a maintained library if HTML is needed. Check links for `javascript:` addresses.

**C3 Validation.** Every endpoint checks type, length and range on the server with a schema. Browser validation is only for convenience.

**C4 Uploads.** Type is checked on the server by content, not only name. Size is limited. Names are generated. Files are served from separate storage or as downloads, never run. Treat SVG and HTML uploads as scripts. Private files need an ownership check or short-lived signed links.

**C5 Server-side fetches (SSRF).** If the server fetches an address a user supplies (webhooks, link previews, imports), allow only expected hosts and block private and metadata addresses, after DNS resolution and on every redirect.

**C6 CSRF.** With cookie sessions, requests that change data are protected by `SameSite` plus a token or an origin check. No GET request changes data.

## D. AI features

**D1** The model's output is untrusted: escape it, and never run it as code or SQL without limits.
**D2** Tools the model can call use the *user's* permissions, because a prompt can be hijacked by text in a page or document it reads.
**D3** No secret, and no other user's data, in the prompt.
**D4** Per-user usage and spending limits exist.

## E. Smart contracts

Check access control on privileged functions, reentrancy, price-oracle manipulation and upgrade keys. Then tell the user plainly that deployed contracts are hard or impossible to patch, and that this check does not replace a specialist audit.

## Output

For each finding: what is wrong, where, how it would be abused, and the exact fix.

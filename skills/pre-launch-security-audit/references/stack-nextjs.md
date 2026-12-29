# Stack guide: Next.js

Read this with checks 2, 3, 4 and 5 when the app uses Next.js. The main risk is that server and browser code sit side by side, so it is easy to lose track of which side a line runs on.

List the entry points first: every `route.ts`, every `"use server"` function, every `pages/api` file and every page that loads private data.

## Items

**N1 Every Server Action checks login and ownership inside itself.** An action can be called with a direct POST request, without opening the page it belongs to. A check in the page, in a layout, or by hiding the button does not protect it. This is the first thing to look for.

**N2 Every Route Handler does the same.** Including `GET`, cron routes and webhooks.

**N3 Proxy is not the lock.** `proxy.ts`, called `middleware.ts` before version 16, is fine for redirecting logged-out visitors. The Next.js team says it is not an authorization boundary and no longer treats ways around it as vulnerabilities. If it is the *only* check on private data, that is a FAIL. Look at its `matcher` as well: paths it skips, and the Server Actions on them, are not covered.

**N4 Layouts are not a lock.** A layout does not run again on every navigation between its pages. Check next to the data.

**N5 Only needed fields reach the browser.** Whatever is passed to a `"use client"` component, or returned by an action, is sent to the browser even if it is never shown. `<Profile user={user} />` with a whole database row is a FAIL.

**N6 Server code stays on the server.** Files that use secrets or the database start with `import "server-only"`, which makes the build fail if a browser component imports them. No secret has a `NEXT_PUBLIC_` name. No secret is copied through `env` in `next.config`, which puts it in the bundle.

**N7 Input is validated.** Action arguments, `params`, `searchParams`, headers and cookies all come from the user, and TypeScript types are not checked when the app runs. Hidden form fields can be changed.

**N8 Private data is not cached for everyone.** Look at `"use cache"`, `unstable_cache`, `fetch` caching, `revalidate` and static rendering. A cached function that returns private data needs the user in its cache key, and the user ID must come from the session.

**N9 Pages do not change data when loaded.** No deleting, logging out or updating while rendering or in a `GET` handler.

**N10 Settings.**
- `images.remotePatterns` does not allow every host
- `serverActions.allowedOrigins` lists only your own domains, with no broad wildcard
- `distDir` does not point into a folder that is served publicly, such as `public/`
- `productionBrowserSourceMaps` is off unless intended
- redirects built from user input are limited to paths inside the app

**N11 The version is patched.** Compare the version in the lockfile with the [Next.js blog](https://nextjs.org/blog) and `npm audit`. Do not rely on memory: releases come often. For reference, the December 2026 security release was 16.5.2 and 15.5.31 and fixed several High issues. A line that no longer gets fixes is a finding too.

## Fixing

The fix that lasts is one `server-only` folder for data access, where each function checks the session and ownership and returns named fields. For an audit fix, start with the exposed action or route, and suggest the larger change separately.

## Sources

[Data security](https://nextjs.org/docs/app/guides/data-security), [Authentication](https://nextjs.org/docs/app/guides/authentication), [Proxy](https://nextjs.org/docs/app/api-reference/file-conventions/proxy), [December 2026 security release](https://nextjs.org/blog/december-2026-security-release). Last checked December 2026.

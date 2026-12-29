# Stack guide: Firebase

Read this with checks 1, 4 and 5 when the app uses Firebase. The browser or phone talks to the data directly, so Security Rules *are* the server-side check.

Look for `firestore.rules`, `database.rules.json`, `storage.rules`, `firebase.json` and `functions/`. If no rules files exist, mark the rules NOT VERIFIED and ask the user to paste them from the **Rules** tab of each product. Files in the project can also be older than what is live, so say which you read.

## Items

**F1 No open rules.** `if true`, `".read": true` at the root, or `allow read, write;` with no condition on private data is Critical. So is test mode: a rule that compares `request.time` with a date is open to everyone until then, and breaks the app afterwards.

**F2 Logged in is not enough.** `if request.auth != null` lets any user read everyone's data, and anyone can usually sign up. With anonymous sign-in switched on, it is close to public. Expect ownership, such as `request.auth.uid == resource.data.ownerId` or a user ID in the path.

**F3 Writes are checked field by field.** `create` checks `request.resource.data` (what is being written). `update` checks `resource.data` (what is there now) as well, or an owner field can be rewritten. Users cannot set `role`, `credits` or `isPaid`; look for an allowed list such as `request.resource.data.diff(resource.data).affectedKeys().hasOnly([...])`. Types and sizes are limited.

**F4 No broad rule cancels a strict one.** If any matching Firestore rule allows a request, it is allowed, so one wide `/{document=**}` rule undoes the careful ones. In Realtime Database, access given at a parent cannot be taken away further down.

**F5 Subcollections have rules.** A Firestore rule on a document does not cover its subcollections. Without a rule they are closed, which is safe; look for a wildcard somebody added to make them work.

**F6 Lists are limited.** `read` covers both `get` and `list`. If people should open one item but not browse all of them, those are separate rules.

**F7 Storage.** The path is tied to the user, and `request.resource.size` and `contentType` are limited. The content type is supplied by the uploader, so it is not proof of what a file is. Download links with a token work for anyone who has the link, whatever the rules say.

**F8 Server code checks for itself.** The Admin SDK and server libraries skip Security Rules. Every function that uses them verifies the ID token (`verifyIdToken`, or `request.auth` in callable functions) and then ownership. HTTP and callable functions can be called by anyone unless the code or its settings say otherwise.

**F9 Roles are set on the server.** Admin status comes from custom claims set with the Admin SDK, or from a document that only the server can write.

**F10 App Check** is enforced where costs could be run up. It makes abuse harder; it does not replace rules or logins. Usually NOT VERIFIED, and missing it is Low or Medium.

**F11 Keys.** The web `apiKey` is public by design; do not report it. If the same key also works for paid Google APIs such as Maps or Gemini, it needs restrictions. A service account JSON file in the project is Critical.

## Testing

Use the local emulator, never the live project: `firebase emulators:start`, with `@firebase/rules-unit-testing`. Test as the owner, as another user and logged out, for read, list, create, update and delete.

## Sources

[Avoid insecure rules](https://firebase.google.com/docs/rules/insecure-rules), [Firestore rules](https://firebase.google.com/docs/firestore/security/get-started), [Field-level rules](https://firebase.google.com/docs/firestore/security/rules-fields), [Custom claims](https://firebase.google.com/docs/auth/admin/custom-claims), [Rules unit tests](https://firebase.google.com/docs/rules/unit-tests). Last checked December 2026.

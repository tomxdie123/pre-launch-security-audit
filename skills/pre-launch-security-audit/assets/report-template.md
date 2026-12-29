# Security Audit: [App name]

**Date:** [date]  **Checks run:** [1-5]  **Code version:** [commit, or "uploaded files"]

## Verdict: [DO NOT LAUNCH / LAUNCH AFTER FIXES / READY, WITH LIMITS]

[Two or three plain sentences: why, and the one thing to do first.]

| | Found | Fixed | Still open |
|---|---|---|---|
| Critical | | | |
| High | | | |
| Medium | | | |
| Low | | | |

## Do this yourself

[Things only the owner can do, in order: rotate keys, dashboard settings, decisions. Omit if none.]

- [ ] [Action, and exactly where to do it]

## Findings

[Highest severity first. One block each.]

### [C1] [Plain-language title]

- **Where:** `path/file.ext:line`
- **What is wrong:** [one or two sentences]
- **What could happen:** [what someone would do, and what they would get]
- **Fix:** [exact change, or short code]
- **Proof:** [what was sent or read, and what came back before the fix]
- **Recheck:** [only if something was fixed: the same proof after the fix, and whether normal use still works]
- **Status:** [Fixed, confirmed / Fixed, not run / Open]

## Secrets

[Never the full value.]

| Type | Where | Starts with | Moved to | Rotate? |
|---|---|---|---|---|

## Personal data map

| Data | Collected at | Stored in | Sent to | Problem | Fix |
|---|---|---|---|---|---|

## Every check

[Write check 4 items as 4.A1, 4.B1 and so on, so they are not confused with finding numbers such as C1.]

| Item | Result | Note |
|---|---|---|
| 1.1 No secrets in source | PASS / FAIL / N/A / NOT VERIFIED | |

## What this audit did not cover

[Every NOT VERIFIED item and how to check it. Then:]

This was an AI-assisted review of source code. It finds common mistakes, not all of them, and does not replace a professional security test. Run check 5 again after any major feature.

# Security Policy

## Supported versions

The latest release is supported.

## Report a vulnerability

Please **do not open a public issue**. Use [private vulnerability reporting](https://github.com/tomxdie123/pre-launch-security-audit/security/advisories/new) and include what you found, how to reproduce it, and what it could lead to.

This is maintained by volunteers. We aim to reply within a week, and will credit you in the fix unless you prefer otherwise.

## In scope

- The scanner printing a secret without masking it
- The scanner running code from, or changing, the project it scans
- Instructions that could make Claude expose secrets, damage a project or attack a third party
- A project being able to talk the skill into hiding its problems

A missed problem or a false alarm is a normal bug: please use the issue forms. The code in `examples/vulnerable-shop` is broken on purpose.

## If you find a problem in someone else's app

Report it privately to that app's owner, not here.

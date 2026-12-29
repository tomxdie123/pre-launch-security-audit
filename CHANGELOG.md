# Changelog

Based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.1.1] - 2026-12-29

Improvements from two blind trials, one on each sample app.

### Added

- Rate limits behind a proxy (3.6), crashes from dropped database connections (3.4), and `sslmode` in the database URL (3.8)
- How to rate outages, open sign-up and flaws with no effect yet, and what to do with incomplete code

### Fixed

- `safe-shop`: all visitors shared one rate limit behind a proxy, a dropped database connection stopped the server, and mismatched payments went unrecorded

## [1.1.0] - 2026-12-29

### Added

- Stack guides for Supabase, Firebase and Next.js, read only when the app uses them
- Fix and recheck: each proof is repeated after the fix, with one attempt to get around it and a test of normal use
- Checks for shared caches (3.10), monitoring (3.11), recovery (3.12), scheduled jobs and internal endpoints (4.A7), file paths (4.C7) and redirects (4.C8)
- Incident plan template
- `examples/safe-shop`, a repaired version of the sample app for testing false alarms

### Changed

- Backups moved from 3.8 to 3.12

## [1.0.1] - 2026-12-29

### Added

- Check 3.4: one malformed request must not stop the app. Later items in check 3 are renumbered.

### Fixed

- The scanner no longer reports its own files when the skill is installed inside the project

## [1.0.0] - 2026-12-29

### Added

- Five-stage audit: secret leaks, personal data flow, production readiness, critical logic and attacker's view
- Audit-first workflow with severity ratings, a launch verdict and safety rules
- Offline secret scanner that masks values and can read git history
- Report template
- Deliberately vulnerable sample app with expected findings
- Claude Code plugin files and an automated release build

[Unreleased]: https://github.com/tomxdie123/pre-launch-security-audit/compare/v1.1.1...HEAD
[1.1.1]: https://github.com/tomxdie123/pre-launch-security-audit/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/tomxdie123/pre-launch-security-audit/compare/v1.0.1...v1.1.0
[1.0.1]: https://github.com/tomxdie123/pre-launch-security-audit/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/tomxdie123/pre-launch-security-audit/releases/tag/v1.0.0

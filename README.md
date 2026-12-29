# Pre-Launch Security Audit

[![Validate](https://github.com/tomxdie123/pre-launch-security-audit/actions/workflows/validate.yml/badge.svg)](https://github.com/tomxdie123/pre-launch-security-audit/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Contributions welcome](https://img.shields.io/badge/contributions-welcome-brightgreen.svg)](CONTRIBUTING.md)

A Claude skill that audits your app for security mistakes before you launch it, then helps you fix them. It is made for apps built with AI tools such as Lovable, Bolt, Replit, Cursor, v0 and Claude Code, and works on any web app, API or mobile backend whose source code you have.

**Author:** Farhan Seth

## What it checks

| # | Check | Examples |
|---|---|---|
| 1 | Secret leaks | Keys in code, in the browser bundle or in git history; missing Supabase RLS |
| 2 | Personal data flow | Emails in logs, extra data sent to third parties, weak password storage |
| 3 | Production readiness | Debug endpoints, error details, headers, rate limits, CORS |
| 4 | Critical logic | Missing ownership checks, prices set by the browser, unverified webhooks, injection |
| 5 | Attacker's view | Reading other users' data, becoming an admin, abusing discounts and trials |

Extra checks load by themselves when your app uses **Supabase**, **Firebase** or **Next.js**.

You get a launch verdict, findings by severity with file and line, the exact fixes, and a list of what could not be verified.

## Install

### Claude app

1. Download `pre-launch-security-audit.skill` from the [latest release](https://github.com/tomxdie123/pre-launch-security-audit/releases/latest), or build it from a copy of this repository with `python tools/build_skill.py`.
2. Upload it where you manage your skills in Claude. Your organisation may need to allow this.

### Claude Code

```text
/plugin marketplace add tomxdie123/pre-launch-security-audit
/plugin install pre-launch-security-audit@farhan-seth-skills
```

Or copy the skill by hand:

```bash
git clone https://github.com/tomxdie123/pre-launch-security-audit.git
mkdir -p ~/.claude/skills
cp -r pre-launch-security-audit/skills/pre-launch-security-audit ~/.claude/skills/
```

## Use

Open your project, or attach it, and ask in your own words:

- "Run a pre-launch security audit on this app."
- "Did I leak any API keys?"
- "Find and fix the security problems before I deploy."
- "I just added payments. Re-check the app."

- "I fixed these. Check that they are really closed."

By default it reports first and changes nothing until you agree. After each fix it repeats the test that showed the problem, tries a way around it, and checks that normal use still works. It asks separately before anything risky, such as rotating keys or changing a live database.

### The secret scanner on its own

Needs Python 3.9 or later. It runs offline and masks every value it finds.

```bash
python skills/pre-launch-security-audit/scripts/scan_secrets.py /path/to/project --history
```

## Limits

This is an AI-assisted code review. It catches common mistakes, not every one, and a good result does not mean an app is secure. If yours handles real money or sensitive data at scale, get a professional security review before launch. Only audit apps you own or have permission to test.

## What is in the repository

```text
skills/pre-launch-security-audit/   The skill
  SKILL.md                          Workflow, severity and safety rules
  references/                       The five checks and the stack guides
  scripts/scan_secrets.py           Offline secret scanner
  assets/                           Report format and incident plan
examples/vulnerable-shop/           Deliberately broken app for trying the skill
examples/safe-shop/                 The same app repaired, for testing false alarms
tests/                              Tests for the scanner and the skill's structure
tools/build_skill.py                Builds the .skill file
```

## Contributing

Contributions are welcome, including from first-time contributors: new checks, false-alarm reports, framework-specific advice and clearer wording. Start with [CONTRIBUTING.md](CONTRIBUTING.md). To report a vulnerability in this project, see [SECURITY.md](SECURITY.md).

## Credits

The five-check structure comes from *5 Security Checks Before You Launch Your App* by [Mayank Shah (@mayankshah_ai)](https://www.instagram.com/mayankshah_ai), a free guide. The checks here are written independently and extended; the guide itself is not included.

That guide in turn names these projects as its inspiration. No code or text from them is included here:

- [Gitleaks](https://github.com/gitleaks/gitleaks)
- [Bearer](https://github.com/bearer/bearer)
- [ECC](https://github.com/affaan-m/ECC)
- [Trail of Bits Skills](https://github.com/trailofbits/skills)

This is an independent community project, not affiliated with or endorsed by any of them, or by Anthropic.

## License

[MIT](LICENSE) © 2026 Farhan Seth

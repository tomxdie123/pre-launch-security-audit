# Contributing

Thank you for helping. You do not need to be a security expert: a confusing sentence or a false alarm is worth reporting.

## Ways to help

- **Report a false alarm or a missed problem** with the issue form. These improve the skill most.
- **Suggest a check**, ideally with a small code example.
- **Improve the scanner** with a new key format, or fewer false matches.
- **Make the wording clearer.** People launching their first app read these reports.

Look for issues labelled `good first issue`. For anything large, open an issue first so we can agree on the approach.

## Make a change

1. Fork the repository and create a branch: `git checkout -b add-webhook-check`.
2. Make the change.
3. Run the tests. They need Python 3.9+ and git, and nothing else:

   ```bash
   python -m unittest discover -s tests -v
   ```

4. Add a line under "Unreleased" in `CHANGELOG.md`.
5. Open a pull request and fill in the template.

## Writing a check

Each check lives in `skills/pre-launch-security-audit/references/`. A good one:

- describes a mistake found in real apps, not only in theory
- says what to look for in code, and what does **not** count, to avoid false alarms
- gives a fix that will not break a live app, or warns when it could
- uses plain words, and explains a term the first time

Keep `SKILL.md` for the workflow and put detail in the reference files; Claude reads those only when needed.

Platform-specific advice goes in a stack guide, `references/stack-<name>.md`, listed in the table in `SKILL.md`. Check each statement against the official documentation, link it, and note the date. Guides for more platforms are very welcome.

If you change behaviour, try the skill on both sample apps and compare the results with each `EXPECTED_FINDINGS.md`: the broken one should fail, and the safe one should not raise false alarms.

## Ground rules

- **Never commit a real secret**, even an expired one. In tests, build fake keys from pieces, as `tests/test_scan_secrets.py` does, so GitHub's own scanner does not block the push.
- **Write your own words.** Do not paste text or rules from other projects unless their licence allows it under MIT. Credit your sources.
- **Keep it defensive.** No working exploits, and nothing that helps attack systems people do not own.
- **No new dependencies in the scanner.** It has to run anywhere Python does.

By contributing you agree that your work is released under the [MIT License](LICENSE), and that you will follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Releases (maintainers)

1. Update the version in `SKILL.md`, `.claude-plugin/plugin.json` and `CITATION.cff`, and date the entry in `CHANGELOG.md`. A test checks that they match.
2. Tag it: `git tag v1.1.0 && git push origin v1.1.0`. The release workflow builds and attaches the `.skill` file.

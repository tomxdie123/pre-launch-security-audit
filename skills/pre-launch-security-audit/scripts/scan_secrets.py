#!/usr/bin/env python3
"""Find likely secrets in a project. Offline, standard library only.

Values are always masked, so the output is safe to share.

Usage:
    python scan_secrets.py PATH [--history] [--json]

Exit codes: 0 nothing found, 1 findings, 2 could not run.
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys

MAX_BYTES = 2_000_000
# Build output is scanned on purpose: it is what the browser receives.
SKIP_DIRS = {".git", "node_modules", "vendor", ".venv", "venv", "__pycache__", "Pods", ".gradle"}
SKIP_EXT = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".gz", ".woff",
    ".woff2", ".ttf", ".otf", ".mp3", ".mp4", ".mov", ".jar", ".class", ".pyc", ".so", ".dll",
}
# This skill's own folder. Its patterns and examples would be reported as findings
# when the skill is installed inside the project being scanned.
OWN_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
SKIP_NAMES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "composer.lock", "Cargo.lock"}

# (rule, severity, regex). Group 1 is the secret. Most specific first.
RULES = [
    ("Private key", "critical", r"(-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY(?: BLOCK)?-----)"),
    ("Stripe secret key", "critical", r"\b((?:sk|rk)_live_[A-Za-z0-9]{16,})"),
    ("Stripe test key", "medium", r"\b((?:sk|rk)_test_[A-Za-z0-9]{16,})"),
    ("Stripe webhook secret", "high", r"\b(whsec_[A-Za-z0-9+/=]{20,})"),
    ("Supabase secret key", "critical", r"\b(sb_secret_[A-Za-z0-9_-]{16,})"),
    ("Anthropic key", "critical", r"\b(sk-ant-[A-Za-z0-9_-]{20,})"),
    ("OpenAI key", "critical", r"\b(sk-(?!ant-)(?:proj-|svcacct-|admin-)?[A-Za-z0-9_-]{32,})"),
    ("AWS access key ID", "critical", r"\b((?:AKIA|ASIA)[A-Z0-9]{16})\b"),
    ("GitHub token", "critical", r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})"),
    ("Google API key", "medium", r"\b(AIza[A-Za-z0-9_-]{35})"),
    ("SendGrid key", "critical", r"\b(SG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,})"),
    ("Slack token", "critical", r"\b(xox[abprs]-[A-Za-z0-9-]{10,})"),
    ("Razorpay live key ID", "medium", r"\b(rzp_live_[A-Za-z0-9]{10,})"),
    ("Password in connection string", "critical",
     r"\b(?:postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|rediss?|amqps?)://[^\s:/@'\"]*:([^\s@'\"]{3,})@"),
    ("JWT", "medium", r"\b(eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,})"),
    ("Fallback for a missing secret", "critical",
     r"(?i)(?:env\.|env\[['\"]|getenv\(['\"]|environ\.get\(['\"])\w*(?:secret|password|passwd|private_key|token|api_?key)\w*"
     r"['\"]?[\])]?\s*(?:\|\||\?\?|,)\s*['\"]([^'\"]+)['\"]"),
    ("Hardcoded credential", "high",
     r"(?i)[\w.-]*(?:secret|password|passwd|api_?key|apikey|access_?token|auth_?token|private_?key)[\w-]*"
     r"['\"]?\s*(?::\s*\w+\s*=|=>|:=|=|:)\s*['\"`]([^'\"`\s]{8,})['\"`]"),
]
RULES = [(name, sev, re.compile(rx)) for name, sev, rx in RULES]
ENV_RULE = re.compile(
    r"^\s*(?:export\s+)?\w*(?:SECRET|PASSWORD|PASSWD|API_?KEY|TOKEN|PRIVATE_KEY)\w*\s*=\s*['\"]?([^\s'\"#]{8,})", re.I)
PUBLIC_SECRET = re.compile(
    r"\b((?:NEXT_PUBLIC|REACT_APP|VITE|NUXT_PUBLIC|EXPO_PUBLIC|GATSBY|PUBLIC)_\w*"
    r"(?:SECRET|SERVICE_ROLE|PASSWORD|PRIVATE|DATABASE_URL|OPENAI|ANTHROPIC|SENDGRID|TWILIO)\w*)")
PLACEHOLDER = re.compile(
    r"(?i)^(?:x{4,}|\*{3,}|\.{3,}|<.*>|\[.*\]|\$\{?.*|\{\{.*|%\(.*|process\.env.*|os\.environ.*|import\.meta.*"
    r"|your[-_ ].*|replace[-_ ]?me.*|placeholder.*|example.*|redacted.*|undefined|null|none)$")
STRICT_LAST = {"Hardcoded credential"}


def mask(value):
    if value.startswith("-----BEGIN"):
        return "-----BEGIN ... (masked)"
    return "{}... ({} chars)".format(value[:4] if len(value) >= 12 else value[:1], len(value))


def entropy(text):
    return -sum(p * math.log2(p) for p in (text.count(c) / len(text) for c in set(text)))


def jwt_role(token):
    """Return the role claim, which separates Supabase's public and secret keys."""
    import base64
    try:
        part = token.split(".")[1]
        data = json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))
        return data.get("role") if isinstance(data, dict) else None
    except Exception:
        return None


def scan_line(line, is_env=False):
    """Yield (rule, severity, masked value) for one line."""
    line = line[:20000]
    taken = []

    def is_new(span):
        if any(a < span[1] and span[0] < b for a, b in taken):
            return False
        taken.append(span)
        return True

    for match in PUBLIC_SECRET.finditer(line):
        yield "Secret-looking name with a browser-visible prefix", "critical", match.group(1)
    for name, severity, regex in RULES:
        for match in regex.finditer(line):
            value = match.group(1)
            if PLACEHOLDER.match(value) or not is_new(match.span(1)):
                continue
            if name in STRICT_LAST and entropy(value) < 2.5:
                continue
            rule, sev = name, severity
            if name == "JWT":
                role = jwt_role(value)
                if role == "anon":
                    rule, sev = "Supabase anon key (public by design; confirm RLS is on)", "info"
                elif role == "service_role":
                    rule, sev = "Supabase service_role key", "critical"
            elif name == "Google API key":
                rule = "Google API key (fine if it is Firebase web config; otherwise restrict it)"
            yield rule, sev, mask(value)
    if is_env:
        match = ENV_RULE.match(line)
        if match and not PLACEHOLDER.match(match.group(1)) and is_new(match.span(1)):
            yield "Value in env file", "high", mask(match.group(1))


def is_env_file(name):
    base = os.path.basename(name).lower()
    return base == ".env" or base.startswith(".env.") or base.endswith(".env")


def is_env_template(name):
    return os.path.basename(name).lower().endswith((".example", ".sample", ".template", ".dist"))


def git(root, *args):
    try:
        done = subprocess.run(["git", "-C", root, *args], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)
        return done.stdout.decode("utf-8", "replace")
    except (OSError, subprocess.CalledProcessError):
        return None


def record(rule, severity, value, path, line, commit=None):
    item = {"severity": severity, "rule": rule, "value": value, "file": path, "line": line}
    if commit:
        item["commit"] = commit
    return item


def scan_tree(root, tracked):
    """Scan files on disk. tracked is None when git is not available."""
    found, skipped = [], []
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS
                         and os.path.realpath(os.path.join(folder, d)) != OWN_DIR)
        for name in sorted(files):
            full = os.path.join(folder, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            if name in SKIP_NAMES or os.path.splitext(name)[1].lower() in SKIP_EXT or os.path.islink(full):
                continue
            env = is_env_file(name)
            # A real .env that git does not track is where secrets belong.
            if env and not is_env_template(name) and tracked is not None and rel not in tracked:
                with open(full, encoding="utf-8", errors="replace") as handle:
                    for number, text in enumerate(handle, 1):
                        for match in PUBLIC_SECRET.finditer(text):
                            found.append(record("Secret-looking name with a browser-visible prefix",
                                                "critical", match.group(1), rel, number))
                continue
            try:
                if os.path.getsize(full) > MAX_BYTES:
                    skipped.append(rel)
                    continue
                with open(full, "rb") as handle:
                    raw = handle.read()
            except OSError:
                skipped.append(rel)
                continue
            if b"\0" in raw[:4096]:
                continue
            for number, text in enumerate(raw.decode("utf-8", "replace").splitlines(), 1):
                for rule, severity, value in scan_line(text, env):
                    found.append(record(rule, severity, value, rel, number))
    return found, skipped


def scan_history(root):
    """Scan every line ever added, on every branch."""
    log = git(root, "log", "--all", "-p", "--unified=0", "--no-color", "--no-ext-diff", "--format=commit:%h")
    if log is None:
        return None
    found, seen, commit, path, number = [], set(), "", "", 0
    for text in log.splitlines():
        if text.startswith("commit:"):
            commit = text[7:]
        elif text.startswith("+++ "):
            path = text[6:] if text.startswith("+++ b/") else ""
            if os.path.realpath(os.path.join(root, path)).startswith(OWN_DIR + os.sep):
                path = ""
        elif text.startswith("@@"):
            hunk = re.search(r"\+(\d+)", text)
            number = int(hunk.group(1)) if hunk else 0
        elif text.startswith("+") and path:
            if os.path.basename(path) not in SKIP_NAMES:
                for rule, severity, value in scan_line(text[1:], is_env_file(path)):
                    if (rule, value, path) not in seen:
                        seen.add((rule, value, path))
                        found.append(record(rule, severity, value, path, number, commit))
            number += 1
    return found


def check_ignore_rules(root, tracked):
    found = []
    if tracked is None:
        return found
    for path in sorted(tracked):
        if is_env_file(path) and not is_env_template(path):
            found.append(record("Env file is tracked by git", "high", "-", path, 0))
    ignored = subprocess.run(["git", "-C", root, "check-ignore", "-q", "--no-index", ".env"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    if not ignored:
        found.append(record(".env is not ignored by git", "medium", "-", ".gitignore", 0))
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(description="Find likely secrets. Values are always masked.")
    parser.add_argument("path")
    parser.add_argument("--history", action="store_true", help="also scan past commits on all branches")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.path)
    if not os.path.isdir(root):
        print("Not a folder: " + args.path, file=sys.stderr)
        return 2

    listing = git(root, "ls-files", "-z")
    tracked = None if listing is None else set(filter(None, listing.split("\0")))
    found, skipped = scan_tree(root, tracked)
    found += check_ignore_rules(root, tracked)
    notes = []
    if tracked is None:
        notes.append("Not a git repository (or git is missing): ignore rules and history were not checked.")
    if args.history and tracked is not None:
        past = scan_history(root)
        if past is None:
            notes.append("Git history could not be read.")
        else:
            now = {(f["rule"], f["value"], f["file"]) for f in found}
            found += [f for f in past if (f["rule"], f["value"], f["file"]) not in now]
    elif tracked is not None:
        notes.append("Git history not scanned; add --history.")
    if skipped:
        notes.append("Not scanned (too large or unreadable): " + ", ".join(skipped))

    order = ["critical", "high", "medium", "info"]
    found.sort(key=lambda f: (order.index(f["severity"]), f["file"], f["line"]))
    if args.json:
        print(json.dumps({"findings": found, "notes": notes}, indent=2))
    else:
        for f in found:
            where = f["file"] + (":" + str(f["line"]) if f["line"] else "")
            if "commit" in f:
                where += " (in history, commit " + f["commit"] + ")"
            print("[{}] {}\n    {}  {}".format(f["severity"].upper(), f["rule"], where, f["value"]))
        print("\n{} finding(s).".format(len(found)))
        for note in notes:
            print("Note: " + note)
        print("Note: a clean result does not prove there are no secrets.")
    return 1 if any(f["severity"] != "info" for f in found) else 0


if __name__ == "__main__":
    sys.exit(main())

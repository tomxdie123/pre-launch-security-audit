import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "skills/pre-launch-security-audit/scripts"))
import scan_secrets as scanner  # noqa: E402

# Fake values, built from pieces so that no secret scanner mistakes them for real ones.
BODY = "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6"
STRIPE = "sk_" + "live_" + BODY
AWS = "AK" + "IA" + "ABCDEFGHIJ234567"
DB = "postgres" + "://admin:" + "hunter2hunter2" + "@db.example/app"


def rules(line, env=False):
    return [(rule, sev) for rule, sev, _ in scanner.scan_line(line, env)]


def supabase(role):
    import base64
    enc = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=")
    return enc({"alg": "HS256"}) + "." + enc({"role": role, "iss": "supabase"}) + "." + BODY


class Lines(unittest.TestCase):
    def test_finds_known_keys(self):
        cases = {
            "Stripe secret key": STRIPE,
            "AWS access key ID": AWS,
            "Password in connection string": DB,
            "Supabase secret key": "sb_" + "secret_" + BODY,
            "Anthropic key": "sk-" + "ant-" + BODY,
            "OpenAI key": "sk-" + "proj-" + BODY,
            "GitHub token": "gh" + "p_" + BODY + "abcdef",
            "Private key": "-----BEGIN RSA " + "PRIVATE KEY-----",
        }
        for rule, value in cases.items():
            with self.subTest(rule):
                self.assertEqual([r for r, _ in rules('const x = "%s"' % value)], [rule])

    def test_generic_credential(self):
        for line in ('const dbPassword = "c0rrect-horse"', "api_key: 'q8W3e7R2t5'", '"client_secret": "q8W3e7R2t5"',
                     'const apiKey: string = "q8W3e7R2t5"'):
            with self.subTest(line):
                self.assertEqual(rules(line), [("Hardcoded credential", "high")])

    def test_fallback_secret(self):
        for line in ('process.env.JWT_SECRET || "dev-secret"', 'os.getenv("JWT_SECRET", "x1")',
                     'os.environ.get("API_KEY", "abc")', 'process.env["AUTH_TOKEN"] ?? "abc"'):
            with self.subTest(line):
                self.assertEqual(rules(line), [("Fallback for a missing secret", "critical")])

    def test_ignores_safe_lines(self):
        for line in ("const password = process.env.DB_PASSWORD", 'password: "your-password-here"',
                     'apiKey: "${API_KEY}"', "SECRET_KEY = os.environ['SECRET_KEY']",
                     'url = "postgres://user:${DB_PASS}@host/db"', 'password: "aaaaaaaaaa"',
                     "NEXT_PUBLIC_SUPABASE_ANON_KEY", "if (password.length < 8) return"):
            with self.subTest(line):
                self.assertEqual(rules(line), [])

    def test_public_prefix(self):
        self.assertEqual(rules("NEXT_PUBLIC_SUPABASE_SERVICE_ROLE_KEY")[0][1], "critical")
        self.assertEqual(rules("import.meta.env.VITE_OPENAI_API_KEY")[0][1], "critical")

    def test_supabase_roles(self):
        self.assertEqual(rules(supabase("anon"))[0][1], "info")
        self.assertEqual(rules(supabase("service_role"))[0], ("Supabase service_role key", "critical"))


class Projects(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.com",
                        "-c", "commit.gpgsign=false", *args], check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)

    def scan(self, *flags):
        out = io.StringIO()
        with redirect_stdout(out):
            code = scanner.main([str(self.root), *flags])
        return code, out.getvalue()

    def test_never_prints_a_full_secret(self):
        self.write("a.js", 'k = "%s"\nd = "%s"\npassword = "short-pw"\n' % (STRIPE, DB))
        for flags in ((), ("--json",)):
            code, out = self.scan(*flags)
            self.assertEqual(code, 1)
            for secret in (STRIPE, BODY, "hunter2hunter2", "short-pw"):
                self.assertNotIn(secret, out)

    def test_untracked_env_is_fine_but_tracked_is_not(self):
        self.git("init")
        self.write(".gitignore", ".env\n")
        self.write(".env", "DB_PASSWORD=c0rrect-horse\n")
        self.git("add", ".gitignore")
        self.assertEqual(self.scan()[0], 0)
        self.git("add", "-f", ".env")
        code, out = self.scan()
        self.assertEqual(code, 1)
        self.assertIn("tracked by git", out)

    def test_missing_ignore_rule(self):
        self.git("init")
        self.write("a.txt", "hi")
        self.assertIn(".env is not ignored", self.scan()[1])

    def test_history(self):
        self.git("init")
        self.write(".gitignore", ".env\n")
        self.write("config.js", "\n" + 'k = "%s"\n' % STRIPE)
        self.git("add", ".")
        self.git("commit", "-m", "one")
        self.write("config.js", "k = process.env.K\n")
        self.git("commit", "-am", "two")
        self.assertEqual(self.scan()[0], 0)
        code, out = self.scan("--history")
        self.assertEqual(code, 1)
        self.assertIn("config.js:2 (in history", out)

    def test_skips_its_own_folder_only(self):
        self.git("init")
        self.write(".gitignore", ".env\n")
        copy = self.root / ".claude/skills/pre-launch-security-audit"
        shutil.copytree(Path(scanner.__file__).parent.parent, copy)
        self.git("add", ".")
        self.git("commit", "-m", "one")
        script = str(copy / "scripts/scan_secrets.py")
        run = [sys.executable, "-B", script, str(self.root), "--history"]
        self.assertEqual(subprocess.run(run, stdout=subprocess.DEVNULL).returncode, 0)
        self.write(".claude/other.js", 'k = "%s"' % STRIPE)
        self.assertEqual(subprocess.run(run, stdout=subprocess.DEVNULL).returncode, 1)

    def test_works_without_git(self):
        self.write("a.txt", "hello")
        code, out = self.scan("--history")
        self.assertEqual(code, 0)
        self.assertIn("not checked", out)

    def test_bad_path(self):
        self.assertEqual(subprocess.run([sys.executable, scanner.__file__, str(self.root / "nope")],
                                        stderr=subprocess.DEVNULL).returncode, 2)


class Example(unittest.TestCase):
    def test_vulnerable_shop(self):
        found, _ = scanner.scan_tree(str(ROOT / "examples/vulnerable-shop"), None)
        self.assertEqual({f["rule"] for f in found if f["file"] == "server.js"},
                         {"Password in connection string", "Fallback for a missing secret"})

    def test_safe_shop_raises_no_alarm(self):
        self.assertEqual(scanner.scan_tree(str(ROOT / "examples/safe-shop"), None), ([], []))


if __name__ == "__main__":
    unittest.main()

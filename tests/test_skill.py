import json
import re
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills/pre-launch-security-audit"
sys.path.insert(0, str(ROOT / "tools"))
import build_skill  # noqa: E402


def read(path):
    return path.read_text(encoding="utf-8")


class Skill(unittest.TestCase):
    def setUp(self):
        self.text = read(SKILL / "SKILL.md")
        self.front = self.text.split("---")[1]

    def test_frontmatter(self):
        self.assertIn("\nname: " + SKILL.name + "\n", self.front)
        description = re.search(r"^description: (.+)$", self.front, re.M).group(1)
        self.assertLessEqual(len(description), 1024)
        self.assertNotRegex(description, r"[<>]")
        self.assertNotIn(": ", description)
        self.assertLess(len(self.text.splitlines()), 500)

    def test_every_bundled_file_is_mentioned_and_exists(self):
        named = set(re.findall(r"`((?:references|scripts|assets)/[\w.-]+)`", self.text))
        real = {p.relative_to(SKILL).as_posix() for p in SKILL.rglob("*")
                if p.is_file() and p.name != "SKILL.md" and "__pycache__" not in p.parts}
        self.assertEqual(named, real)

    def test_versions_match(self):
        version = re.search(r'version: "([\d.]+)"', self.front).group(1)
        self.assertEqual(json.loads(read(ROOT / ".claude-plugin/plugin.json"))["version"], version)
        self.assertIn("\nversion: " + version + "\n", read(ROOT / "CITATION.cff"))
        self.assertIn("## [" + version + "]", read(ROOT / "CHANGELOG.md"))

    def test_local_links(self):
        for page in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\(([^)#]+)\)", read(page)):
                if "://" not in link:
                    self.assertTrue((page.parent / link).exists(), "%s -> %s" % (page.name, link))

    def test_checks_have_no_duplicate_ids(self):
        for page in (SKILL / "references").glob("*.md"):
            ids = re.findall(r"^\*\*([A-Z]?\d+(?:\.\d+)?) ", read(page), re.M)
            self.assertTrue(ids, page.name)
            self.assertEqual(len(ids), len(set(ids)), page.name)

    def test_package(self):
        with zipfile.ZipFile(build_skill.build()) as archive:
            names = archive.namelist()
        self.assertIn(SKILL.name + "/SKILL.md", names)
        self.assertFalse([n for n in names if "pycache" in n])


if __name__ == "__main__":
    unittest.main()

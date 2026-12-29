#!/usr/bin/env python3
"""Package the skill folder as dist/pre-launch-security-audit.skill (a zip file)."""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "pre-launch-security-audit"


def build():
    source = ROOT / "skills" / NAME
    target = ROOT / "dist" / (NAME + ".skill")
    target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(source.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and path.name != ".DS_Store":
                archive.write(path, path.relative_to(source.parent).as_posix())
    return target


if __name__ == "__main__":
    print("Built", build())

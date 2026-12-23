#!/usr/bin/env python3
"""Build dist/open-exam-studio-skill.zip, the small package people drop into an AI chat.

Kept to 10 files or fewer because Gemini rejects larger ZIP files.
"""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = [
    "SKILL.md", "README.md", "README.en.md", "LICENSE", "index.html", "schema.json", "scripts/validate_bank.py",
    *sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "profiles").glob("*.json")),
]
LIMIT = 10


def build(out):
    if len(FILES) > LIMIT:
        raise SystemExit(f"{len(FILES)} files; the limit is {LIMIT}")
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name in FILES:
            z.write(ROOT / name, f"open-exam-studio/{name}")
    return out


if __name__ == "__main__":
    print(build(ROOT / "dist" / "open-exam-studio-skill.zip"))

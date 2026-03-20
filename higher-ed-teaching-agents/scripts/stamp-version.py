#!/usr/bin/env python3
"""
Stamp a version number into every SKILL.md frontmatter in the project.

Usage (from project root):
    python3 scripts/stamp-version.py 1.2.0

Run before tagging a Git release:
    python3 scripts/stamp-version.py 1.2.0
    git add skills/ orchestrator/
    git commit -m "chore: stamp version 1.2.0 in SKILL.md files"
    git tag v1.2.0
    git push origin main --tags
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def stamp(path: Path, version: str) -> bool:
    text = path.read_text(encoding="utf-8")
    # Replace existing version line
    if re.search(r"^version:", text, re.MULTILINE):
        new_text = re.sub(r"^version:.*$", f"version: {version}", text, flags=re.MULTILINE)
    else:
        # Insert version after description line inside frontmatter
        new_text = re.sub(
            r"(^description:.*$)",
            rf"\1\nversion: {version}",
            text,
            count=1,
            flags=re.MULTILINE,
        )
    if new_text != text:
        path.write_text(new_text, encoding="utf-8")
        return True
    return False

def main():
    if len(sys.argv) != 2:
        print(f"Usage: python3 {sys.argv[0]} <version>   (e.g. 1.0.0)")
        sys.exit(1)

    version = sys.argv[1].lstrip("v")
    targets = list((ROOT / "skills").glob("*/SKILL.md")) + [ROOT / "orchestrator" / "SKILL.md"]

    updated = 0
    for path in sorted(targets):
        if stamp(path, version):
            print(f"  stamped {path.relative_to(ROOT)}")
            updated += 1

    print(f"\n{updated}/{len(targets)} SKILL.md files stamped with version {version}.")

if __name__ == "__main__":
    main()

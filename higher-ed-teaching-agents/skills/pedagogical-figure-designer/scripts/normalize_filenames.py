#!/usr/bin/env python3
"""Normalize generated figure filenames to a predictable slug format."""
from __future__ import annotations

import re
import sys
from pathlib import Path


def slugify(name: str) -> str:
    name = name.strip().lower()
    name = re.sub(r"[^a-z0-9._-]+", "-", name)
    name = re.sub(r"-+", "-", name).strip("-")
    return name


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: normalize_filenames.py <file> [<file> ...]")
        return 2
    for item in sys.argv[1:]:
        path = Path(item)
        target = path.with_name(slugify(path.name))
        if target != path:
            path.rename(target)
            print(f"Renamed {path} -> {target}")
        else:
            print(f"No change: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

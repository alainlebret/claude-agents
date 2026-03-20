#!/usr/bin/env python3
"""Lightweight PlantUML source sanity check."""
from __future__ import annotations

import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: validate_plantuml.py <file.puml>")
        return 2
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    if "@start" not in text or "@end" not in text:
        print("PlantUML source should contain @start... and @end... markers.")
        return 1
    print("PlantUML source looks structurally valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

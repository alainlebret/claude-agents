#!/usr/bin/env python3
"""Minimal SVG validation helper for generated pedagogical figures."""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: validate_svg.py <file.svg>")
        return 2
    path = Path(sys.argv[1])
    try:
        tree = ET.parse(path)
        root = tree.getroot()
    except Exception as exc:
        print(f"Invalid SVG: {exc}")
        return 1
    if not root.tag.endswith('svg'):
        print("Invalid SVG: root element is not <svg>.")
        return 1
    print("SVG looks structurally valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

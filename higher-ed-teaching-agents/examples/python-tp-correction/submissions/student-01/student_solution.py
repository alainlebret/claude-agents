"""Log analyser — TP Python L3.
Student 01 — complete, clean implementation; missing student-side tests.
"""

import re
from collections import Counter


LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) "
    r"(?P<level>[A-Z]+) "
    r"(?P<message>.+)$"
)


def parse_line(line: str) -> dict | None:
    """Parse a single log line.

    Returns a dict with keys 'timestamp', 'level', 'message'
    or None if the line is malformed.
    """
    line = line.rstrip("\n")
    match = LOG_PATTERN.match(line)
    if match is None:
        return None
    return match.groupdict()


def count_levels(entries: list[dict]) -> dict[str, int]:
    """Count occurrences of each log level.

    Args:
        entries: list of dicts produced by parse_line (None values excluded).

    Returns:
        dict mapping level string to count, sorted by descending count.
    """
    counts: Counter = Counter(entry["level"] for entry in entries)
    return dict(counts.most_common())


def render_report(counts: dict[str, int]) -> str:
    """Render a human-readable summary of level counts.

    Output format (one line per level, sorted by descending count):
        LEVEL : N occurrences
    """
    lines = [f"{level} : {n} occurrence{'s' if n > 1 else ''}"
             for level, n in counts.items()]
    return "\n".join(lines)


def analyse(filepath: str) -> str:
    """Full pipeline: read file, parse, count, render."""
    entries = []
    with open(filepath, encoding="utf-8") as fh:
        for line in fh:
            entry = parse_line(line)
            if entry is not None:
                entries.append(entry)
    counts = count_levels(entries)
    return render_report(counts)

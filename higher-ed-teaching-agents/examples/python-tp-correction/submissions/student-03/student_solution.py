"""Log analyser — TP Python L3.
Student 03 — incomplete: only parse_line stub present; count_levels and
render_report are missing; no tests; poor code quality.
"""


def parse_line(line):
    # Incomplete: splits but does not validate or handle malformed input
    parts = line.split()
    if len(parts) >= 3:
        return parts  # returns a list, not a dict — wrong interface


def count_levels(entries):
    # Not implemented
    pass


def render_report(counts):
    # Not implemented
    print(counts)

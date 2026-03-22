"""Log analyser — TP Python L3.
Student 02 — partial implementation: parse_line and count_levels work for
normal cases but malformed lines crash the program; render_report order is
wrong (alphabetical instead of by frequency); no student tests.
"""


def parse_line(line):
    # Split on spaces — assumes well-formed lines only
    parts = line.strip().split(" ", 3)
    if len(parts) < 4:
        return None  # minimal guard, no regex
    date, time, level, message = parts
    return {"timestamp": date + " " + time, "level": level, "message": message}


def count_levels(entries):
    counts = {}
    for e in entries:
        lvl = e["level"]
        if lvl in counts:
            counts[lvl] += 1
        else:
            counts[lvl] = 1
    # BUG: sorted alphabetically, not by frequency
    return dict(sorted(counts.items()))


def render_report(counts):
    # Format differs from spec: uses '-' instead of ':' and no plural
    lines = []
    for level, n in counts.items():
        lines.append(f"{level} - {n}")
    return "\n".join(lines)


def analyse(filepath):
    entries = []
    with open(filepath) as f:
        for line in f:
            # BUG: no malformed-line protection — parse_line can return None
            # but we still append it; downstream code will crash on None["level"]
            entry = parse_line(line)
            entries.append(entry)
    counts = count_levels(entries)
    return render_report(counts)

# Python Lab — Log Parser

Students must implement:
- `parse_line(line: str) -> tuple[str, str] | None`
- `count_levels(lines: list[str]) -> dict[str, int]`
- `render_report(counts: dict[str, int]) -> str`

Input lines follow:
`2026-03-15T10:42:11 INFO service started`

Malformed lines must be ignored.
The final report must list levels by descending frequency and then alphabetical order.

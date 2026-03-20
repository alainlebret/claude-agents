# TP Python — Analyseur de logs

Les étudiants doivent implémenter :
- `parse_line(line: str) -> tuple[str, str] | None`
- `count_levels(lines: list[str]) -> dict[str, int]`
- `render_report(counts: dict[str, int]) -> str`

Les lignes d’entrée suivent la forme :
`2026-03-15T10:42:11 INFO service started`

Les lignes mal formées doivent être ignorées.
Le rapport final doit lister les niveaux par fréquence décroissante, puis par ordre alphabétique.

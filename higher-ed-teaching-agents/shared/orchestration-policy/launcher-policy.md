# Launcher Policy

The local launcher layer exists to make orchestration:
- explicit,
- reproducible,
- inspectable,
- benchmarkable.

## Minimum launcher outputs
For every non-trivial workflow run:
- `mission.json` must exist
- `execution-plan.json` must be created or refreshed
- `run-manifest.json` must be created or refreshed
- `quality-report.json` must be created or refreshed

## Rules
- The launcher must never silently invent missing critical inputs.
- The launcher must report missing artifacts as failures, not patch them implicitly.
- A workflow may remain in `review` status if production artifacts are placeholders.
- Quality gates must be stored in structured JSON, not only printed to the terminal.

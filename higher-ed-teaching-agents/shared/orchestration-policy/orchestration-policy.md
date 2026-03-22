# Orchestration Policy

Every non-trivial workflow must emit `mission.json`, `execution-plan.json`, `run-manifest.json`, and at least one audit or benchmark artifact.

## Execution flow

```
┌─────────────────────────────────────────────────────────────────────┐
│  INPUT: instructor request + optional mission.json                  │
└────────────────────────┬────────────────────────────────────────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │   route_workflow.py  │  (skip if --workflow given)
              │  workflow-router     │
              │  → routing-decision  │
              └──────────┬───────────┘
                         │  selected_workflow
                         ▼
              ┌──────────────────────┐
              │  validate_mission.py │  pre-flight: required fields,
              │                      │  level, evaluation_mode
              └──────────┬───────────┘
                         │  PASS
                         ▼
              ┌──────────────────────┐
              │  validate_artifact   │  workflow-spec.json schema +
              │  (workflow-spec)     │  skill references
              └──────────┬───────────┘
                         │  PASS
                         ▼
              ┌──────────────────────┐
              │ build_execution_plan │  execution_order →
              │                      │  execution-plan.json
              └──────────┬───────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │  check_quality_gate  │  artifact_exists,
              │                      │  json_field_equals,
              │                      │  threshold_max,
              │                      │  command_exit_zero …
              │  → quality-report    │
              └──────────┬───────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │ check_language_policy│  French/English artifact
              │                      │  classification + policy
              │  → language-report   │  (skipped for create-figures)
              └──────────┬───────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │    finalize_run.py   │  consolidate artifacts →
              │                      │  run-manifest.json
              └──────────┬───────────┘
                         │  optional: --simulate-run-dir
                         ▼
              ┌──────────────────────┐
              │ simulate_multi_agent │  isolated run directory
              │  → runs/RUN-*/       │  RUN-{WORKFLOW}-{TS}-{UUID}
              └──────────┬───────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │  render_final_report │  → final-report.md
              └──────────────────────┘

Status propagation:  pass → review → fail  (monotone, never downgraded)
Human review gates:  any quality gate with severity "warning" or
                     human_review_required_if conditions → set status=review
Blocking gates:      severity "required" failures → overall_status=fail
                     → pipeline halts before finalize_run
```

## Mandatory artifacts per run

| Artifact | Produced by | Blocked if missing |
|---|---|---|
| `mission.json` | instructor / mission-framer | `validate_mission.py` exits 1 |
| `execution-plan.json` | `build_execution_plan.py` | `check_quality_gate.py` cannot run |
| `quality-report.json` | `check_quality_gate.py` | `finalize_run.py` exits 1 |
| `run-manifest.json` | `finalize_run.py` | pipeline considered incomplete |

## Invariants

- The launcher must never silently invent missing critical inputs.
- Quality gate results must be stored in structured JSON, not only printed.
- A workflow may remain in `review` status if production artifacts are placeholders.
- Optional skills (workflow-router, cost-time-optimizer, …) are resolved before `build_execution_plan` and do not alter mandatory artifact requirements.

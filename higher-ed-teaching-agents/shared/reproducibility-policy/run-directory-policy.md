# Run Directory Policy

Each workflow execution must create an isolated run directory.

## Required run artifacts
- `mission.snapshot.json`
- `execution-plan.json`
- `run-manifest.json`
- `step-log.jsonl`
- `quality-report.json`
- `final-report.md`

## Rules
- Never overwrite another run directory.
- Copy or snapshot mission inputs into the run directory.
- Store timestamps for each executed step.
- Store the workflow identifier and example source path.
- Final status must be one of: `initialized`, `running`, `good`, `review`, `fail`.

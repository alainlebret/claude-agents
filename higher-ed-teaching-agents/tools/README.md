# Local Orchestration Tools

These scripts provide a disciplined launcher layer and a simulated multi-agent run engine.

## Scripts
- `validate_mission.py` — pre-flight validation of `mission.json`
- `validate_artifact.py` — schema validation of workflow-spec, execution-plan, run-manifest, quality-report
- `build_execution_plan.py` — derives `execution-plan.json` from a workflow-spec and mission
- `check_quality_gate.py` — evaluates quality gates and writes `quality-report.json`
- `check_language_policy.py` — verifies language consistency across artifacts
- `finalize_run.py` — produces `run-manifest.json` from actual outputs
- `simulate_multi_agent_run.py` — simulates a multi-agent run and invokes `check_quality_gate.py`
- `run_workflow.py` — full pipeline launcher (route(optional) → validate → plan → quality → language → simulate → report)
- `render_final_report.py` — renders `final-report.md` from a completed run directory
- `route_workflow.py` — deterministic workflow router that ranks workflow specs and emits `routing-decision.json`
- `check_academic_integrity.py` — detects suspicious similarity/collusion patterns and emits `integrity-report.json` + evidence cases

## Workflow routing
`route_workflow.py` chooses one workflow from `workflows/*/workflow-spec.json` using deterministic scoring over request text + workflow metadata.

Example:

```bash
python3 tools/route_workflow.py \
  --request "Create an M1 Java machine exam, 2h" \
  --workflows-root workflows \
  --mission ./mission.json \
  --output ./routing-decision.json
```

`run_workflow.py` can route automatically when you pass a request:

```bash
python3 tools/run_workflow.py \
  --request "Create an M1 Java machine exam, 2h" \
  --example ./examples/java-exam
```

## Language governance
`check_language_policy.py` verifies consistency between:
- `mission.json`
- workflow language constraints
- selected final artifacts

Language report status:
- `pass`: expected language detected
- `review`: ambiguous/mixed language, manual verification required
- `fail`: forbidden English terminology detected in French pedagogical artifacts

## Quality gate semantics
`check_quality_gate.py` evaluates quality gates from `execution-plan.json`.

- Gate status: `pass` | `review` | `fail`
- Gate severity: `required` | `warning`
- Workflow `overall_status`:
  - `fail` if at least one `required` gate fails
  - `review` if no required gate fails but at least one gate is `review`
  - `pass` otherwise

Supported executable gate types:
- `artifact_exists`
- `directory_nonempty`
- `json_field_equals`
- `threshold_max`
- `command_exit_zero`
- `manual_attestation`

Security notes for `command_exit_zero`:
- timeout is capped (`<= 300s`)
- only allowlisted toolchain commands are accepted
- command output is redacted in quality reports on failure

Legacy descriptive gates (`id`/`label`/`check` only) are still accepted. The checker infers artifact-presence checks when possible and marks non-executable legacy gates as `review` (manual attestation required).

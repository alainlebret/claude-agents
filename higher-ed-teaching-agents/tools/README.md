# Local Orchestration Tools

These scripts provide a disciplined launcher layer and a simulated multi-agent run engine.

## Scripts
- `build_execution_plan.py`
- `finalize_run.py`
- `check_quality_gate.py`
- `check_language_policy.py`
- `run_workflow.py`
- `simulate_multi_agent_run.py`
- `render_final_report.py`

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

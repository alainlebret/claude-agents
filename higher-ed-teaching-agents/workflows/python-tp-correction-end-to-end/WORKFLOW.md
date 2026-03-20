# Workflow — Python TP Correction End-to-End

## Purpose
Correct Python lab submissions end-to-end with evidence traces, scores, and quality controls.

## Primary chain
1. `pedagogical-mission-framer`
2. `rubric-builder`
3. `test-and-oracle-builder`
4. `submission-evaluator`
5. `scientific-and-pedagogical-auditor`
6. `evaluation-and-quality-harness`

## Optional extensions
- `dataset-and-input-factory` — Add missing datasets/fixtures before correction
- `orchestration-policy-enforcer` — Final policy gate

## Mandatory outputs
- `mission.json`
- `statement.md`
- `rubric.md`
- `scores.json`
- `quality-report.json`
- `run-manifest.json`

## Recommended outputs
- `evidence/` with per-submission traces
- benchmark artifacts for correction stability when required

## Control points
- Score attribution must be evidence-backed.
- Rubric criteria should be testable and non-overlapping.
- Any ambiguous grading decision must be flagged for human review.

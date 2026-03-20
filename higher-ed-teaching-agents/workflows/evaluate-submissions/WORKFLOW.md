# Workflow — Evaluate Submissions

## Purpose
Evaluate a batch of student submissions for a practical assignment or project using an evidence-first grading protocol.

## Primary chain
1. `submission-evaluator` — Produce per-submission evidence from artifacts and tests
2. `scientific-and-pedagogical-auditor` — Check fairness, reproducibility, and non-double-penalty compliance
3. `evaluation-and-quality-harness` — Consolidate scores and quality artifacts

## Optional extensions
- `test-and-oracle-builder` — Run before evaluator when additional automated oracles are needed
- `orchestration-policy-enforcer` — Run as last step for policy conformance

## Inputs expected
- `mission.json`
- `statement.md`
- `rubric.md`
- submission batch directory/files

## Mandatory outputs
- `scores.json`
- `evidence/` (one trace per submission)
- `quality-report.json`
- `run-manifest.json`

## Control points
- Every score must map to explicit evidence.
- No criterion should penalize the same defect twice.
- Missing or malformed submissions must be handled consistently and traceably.

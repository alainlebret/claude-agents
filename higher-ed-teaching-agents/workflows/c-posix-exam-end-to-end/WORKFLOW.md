# Workflow — C/POSIX Exam End-to-End

## Purpose
Create and validate a full C/POSIX machine exam package with statement, rubric, reference code, tests, and quality gates.

## Primary chain
1. `pedagogical-mission-framer`
2. `exam-and-assessment-designer`
3. `rubric-builder`
4. `reference-code-engineer`
5. `test-and-oracle-builder`
6. `scientific-and-pedagogical-auditor`
7. `evaluation-and-quality-harness`

## Mandatory outputs
- `mission.json`
- `statement.md`
- `rubric.md`
- `reference/BUILD.md`
- `reference/Makefile`
- `reference/supervisor.c`
- `tests/test-matrix.md`
- `quality-report.json`
- `run-manifest.json`

## Quality controls
- Required artifacts must exist and be coherent.
- Rubric must map to observable evidence and test hooks.
- Auditor go/no-go required before distribution.

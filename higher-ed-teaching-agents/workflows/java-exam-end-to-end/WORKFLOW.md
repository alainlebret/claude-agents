# Workflow — Java Exam End-to-End

## Purpose
Create a rigorous, gradeable Java machine exam package with executable compile/run gates.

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
- `reference/src/Main.java`
- `tests/test-matrix.md`
- `quality-report.json`
- `run-manifest.json`

## Quality controls
- Java source must compile with `javac`.
- Reference program must run on nominal sample input.
- Auditor go/no-go must be reviewed before release.

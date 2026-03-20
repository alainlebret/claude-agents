# Workflow — C++ Exam End-to-End

## Purpose
Create a rigorous, gradeable C++ machine exam package with executable build/test gates.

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
- `reference/CMakeLists.txt`
- `reference/src/main.cpp`
- `tests/test-matrix.md`
- `quality-report.json`
- `run-manifest.json`

## Quality controls
- CMake configure must succeed.
- Build must succeed.
- Tests must pass through `ctest`.
- Auditor go/no-go must be reviewed before release.

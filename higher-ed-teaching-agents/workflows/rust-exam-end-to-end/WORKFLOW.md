# Workflow — Rust Exam End-to-End

## Purpose
Create a rigorous, gradeable Rust machine exam package with executable cargo build/test gates.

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
- `reference/Cargo.toml`
- `reference/src/main.rs`
- `tests/test-matrix.md`
- `quality-report.json`
- `run-manifest.json`

## Quality controls
- Reference project must build with `cargo build`.
- Reference tests must pass with `cargo test`.
- Auditor go/no-go must be reviewed before release.

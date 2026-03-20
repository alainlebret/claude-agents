# Workflow — Create TP (Lab Session)

## Purpose
Design a technically feasible lab session with a clear setup, milestones, deliverables, grading hooks, and a reference solution.

## Primary chain
1. `pedagogical-mission-framer` — Frame the lab request into a precise mission.json
2. `tp-lab-designer` — Design the lab session structure, milestones, and deliverables
3. `dataset-and-input-factory` — Generate synthetic datasets, input files, and edge-case inputs
4. `reference-code-engineer` — Produce the reference solution and build files
5. `test-and-oracle-builder` — Build the test suite and grading oracle
6. `rubric-builder` — Build the grading rubric
7. `scientific-and-pedagogical-auditor` — Audit feasibility and correctness

## Optional extensions
- `domain-context-scenario-builder` — Embed the lab in a professional sector scenario
- `pedagogical-figure-designer` — Generate architecture or flow diagrams
- `language-and-terminology-governor` — Enforce bilingual policy when required
- `orchestration-policy-enforcer` — Final policy gate

## Inputs expected
- Level (L1–M2)
- Topic (e.g. POSIX threads, SQL joins, HTTP parsing)
- Duration (e.g. 3h session)
- Tools and environment (e.g. GCC, Python 3.11, PostgreSQL)
- Prerequisites

## Mandatory outputs
- `mission.json`
- `statement.md` — lab subject given to students
- `rubric.md` — grading rubric
- `reference/` — reference solution and build files
- `tests/` — test suite or test matrix
- `data/` — synthetic inputs (when applicable)
- `quality-report.json`
- `run-manifest.json`

## Control points
- Lab is completable within the stated duration by the target cohort.
- Reference solution passes all tests.
- Every rubric criterion is exercised by at least one test.
- Inputs cover nominal, edge, and error cases.
- Setup instructions are self-contained and reproducible.

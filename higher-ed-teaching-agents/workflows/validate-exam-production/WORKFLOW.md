# Workflow — Validate Exam Production

## Purpose
Validate all exam artifacts before student distribution: scientific accuracy, grading fairness, language consistency, and reproducibility of reference materials.

## Primary chain
1. `scientific-and-pedagogical-auditor` — Audit statement, rubric, and reference materials for defects
2. `orchestration-policy-enforcer` — Verify all mandatory artifacts and policies are satisfied

## Optional extensions
- `language-and-terminology-governor` — Run first when `language_mode` is `primary-with-secondary-companions`
- `evaluation-and-quality-harness` — Run after auditor to verify reference solution and test suite consistency

## Inputs expected
- `mission.json`
- `statement.md` — exam subject
- `rubric.md` — grading rubric
- `reference/` — reference solution (for machine exams)
- `tests/` — test suite (for machine exams)

## Mandatory outputs
- `validation-report.md` — auditor findings and go/no-go verdict
- `quality-report.json`
- `run-manifest.json`

## Control points
- Statement is scientifically accurate and free of ambiguity.
- Rubric points are computable and criteria are unambiguous.
- No critical defects remain unresolved.
- Language policy is satisfied if bilingual mode is active.
- Policy gate is passed before distribution is authorised.

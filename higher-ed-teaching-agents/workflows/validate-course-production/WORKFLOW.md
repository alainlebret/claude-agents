# Workflow — Validate Course Production

## Purpose
Validate all course artifacts before publication: scientific accuracy, pedagogical coherence, workload realism, language consistency, and completeness of all required materials.

## Primary chain
1. `scientific-and-pedagogical-auditor` — Audit course content for defects and workload realism
2. `orchestration-policy-enforcer` — Verify all mandatory artifacts and policies are satisfied

## Optional extensions
- `language-and-terminology-governor` — Run first when `language_mode` is `primary-with-secondary-companions`
- `evaluation-and-quality-harness` — Run after auditor to verify all referenced lab and exam artifacts are present

## Inputs expected
- `mission.json`
- `course-plan.md` — session sequence and structure
- Lecture notes, lab sessions, and assessments (optional but checked if present)

## Mandatory outputs
- `validation-report.md` — auditor findings and go/no-go verdict
- `quality-report.json`
- `run-manifest.json`

## Control points
- All learning outcomes are observable and mapped to at least one assessment.
- Total workload is realistic for the stated level and duration.
- No critical defects remain unresolved.
- Language policy is satisfied if bilingual mode is active.
- Policy gate is passed before course materials are published.

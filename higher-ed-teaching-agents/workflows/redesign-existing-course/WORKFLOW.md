# Workflow — Redesign Existing Course

## Purpose
Audit an existing course and produce a revised version addressing identified weaknesses in scientific accuracy, pedagogical progression, workload, or assessment alignment.

## Primary chain
1. `pedagogical-mission-framer` — Capture redesign goals and constraints in mission.json
2. `course-redesign-analyst` — Audit the existing material and produce a structured critique
3. `course-writer` — Rewrite or patch the flagged sections
4. `rubric-builder` — Revise or rebuild assessment rubrics to match updated outcomes
5. `scientific-and-pedagogical-auditor` — Validate that defects identified in the audit are resolved

## Optional extensions
- `tp-lab-designer` — Redesign lab sessions if flagged as problematic
- `exam-and-assessment-designer` — Redesign assessments if flagged as misaligned
- `pedagogical-figure-designer` — Replace or create figures
- `domain-context-scenario-builder` — Re-embed examples in a more relevant domain
- `language-and-terminology-governor` — Fix terminology drift
- `orchestration-policy-enforcer` — Final policy gate

## Inputs expected
- Existing course material (lecture notes, labs, assessments)
- Known weaknesses or student feedback (if available)
- Target level and audience (may be changing)
- Constraints (tools, duration, institutional requirements)

## Mandatory outputs
- `mission.json` (updated to reflect redesign goals)
- `audit-report.md` — structured critique of the original material
- Revised course content
- Updated rubrics
- `quality-report.json`
- `run-manifest.json`

## Control points
- Every defect flagged in the audit is either fixed or explicitly deferred with justification.
- Scientific correctness is verified on all revised sections.
- Updated learning outcomes are observable and measurable.
- Workload is re-evaluated after revisions.
- The auditor's go/no-go verdict covers the revised version, not just the original.

# Workflow — Create Course

## Purpose
Create rigorous course material for a full module or semester: lecture notes, lab sessions, a project, and assessment instruments, all sequenced and pedagogically coherent.

## Primary chain
1. `pedagogical-mission-framer` — Frame informal request into a precise mission.json
2. `course-writer` — Produce lecture notes, sequencing, and session plans
3. `rubric-builder` — Build the core grading rubric aligned with the mission
4. `scientific-and-pedagogical-auditor` — Audit coherence, feasibility, and rigor

## Optional extensions
- `tp-lab-designer` — Design lab sessions for each practical session
- `project-fil-rouge-designer` — Design the semester project or capstone (if applicable)
- `exam-and-assessment-designer` — Design the final exam or summative assessment
- `pedagogical-figure-designer` — Generate figures, diagrams, and memory maps
- `domain-context-scenario-builder` — Embed content in a professional sector scenario
- `language-and-terminology-governor` — Enforce bilingual policy when required
- `orchestration-policy-enforcer` — Final policy gate

## Inputs expected
- Level (L1–M2 or professional)
- Topic or module name
- Duration (number of weeks / hours)
- Prerequisites
- Teaching constraints (tools, environment)

## Mandatory outputs
- `mission.json`
- Lecture notes per session
- Lab session specifications
- Project specification (if applicable)
- Final exam statement and rubric
- `quality-report.json`
- `run-manifest.json`

## Control points
- Learning outcomes are observable and mapped to assessments.
- Workload is realistic for the stated level and duration.
- Labs are self-contained and reproducible.
- Progression is coherent: each session builds on the previous.
- All assessments are aligned with stated learning outcomes.

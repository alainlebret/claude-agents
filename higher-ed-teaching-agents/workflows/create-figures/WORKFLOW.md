# Workflow: Create pedagogical figures

## Objective
Identify, specify, generate, and validate the figures needed by a course, TD, TP, exam, or project.

## Steps
1. Run `pedagogical-mission-framer` if the target audience or medium is still vague.
2. Run the content-producing skill first when needed (`course-writer`, `tp-lab-designer`, `exam-and-assessment-designer`, or `project-fil-rouge-designer`).
3. Run `pedagogical-figure-designer` to detect necessary figures and produce source files.
4. Run `scientific-and-pedagogical-auditor` on the resulting text + figures package.

## Mandatory deliverables
- `figures/figure-index.md`
- `figures/specs/*`
- `figures/src/*`
- optional `figures/captions.md`

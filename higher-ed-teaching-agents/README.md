# Higher Ed Teaching Agents

> [Version française](README.fr.md)

An AI-powered toolkit for CS instructors. Describe what you need — an exam, a lab, a course, a grading run — and Claude generates complete pedagogical artifacts for you.

---

## What problem does this solve?

Writing a rigorous exam takes hours: designing questions, building a rubric, writing a reference solution, making a test suite, checking coherence between all of it. This project automates that pipeline. You describe your pedagogical intent; Claude does the rest and validates the output before handing it to you.

---

## What you get

A single `/teaching` command inside Claude Code that drives 28 specialist AI agents across 16 workflows:

| You say | Claude produces |
|---|---|
| "Create an L3 exam on POSIX system calls, 2h" | Statement, rubric, teacher notes, reference solution, tests, quality report |
| "Design a Python lab on log parsing, 3 weeks" | Lab spec, datasets, reference solution, test oracle, grading rubric |
| "Grade these student submissions" | Per-student evidence files, scores, audit of fairness |
| "Check these submissions for plagiarism" | Similarity clusters, forensic evidence per pair, no-auto-penalty guardrail |
| "Generate personalized feedback for each student" | Per-student adaptive comments calibrated to their score and errors |
| "Export this exam to Moodle" | LMS-compatible package ready to import |
| "Create a full OS course, M1 level, 30h" | Course plan, session notes, labs, project spec, exam, rubrics |
| "Redesign this old course — here are the problems" | Audit report, revised content, updated rubrics |

All artifacts are automatically validated for coherence, language policy, and completeness.

---

## Requirements and tests

- **[Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview)** — Anthropic's AI coding assistant (`claude --version` to check)
- **Python 3** — standard library only, no `pip install` needed

> If you don't have Claude Code yet, see the [installation guide](https://docs.anthropic.com/en/docs/claude-code/getting-started).

To run the test suite (requires `pytest`):

```bash
cd higher-ed-teaching-agents
pip install pytest
python3 -m pytest tests/ -v
```

---

## Quick start (5 minutes)

```bash
# 1. Clone the project
git clone https://github.com/alainlebret/claude-agents.git
cd claude-agents/higher-ed-teaching-agents

# 2. Install the /teaching command (run once)
bash install.sh

# 3. Create a working folder for your course or exam
mkdir -p ~/Documents/teaching/my-first-exam
cd ~/Documents/teaching/my-first-exam

# 4. Open Claude Code
claude
```

Then type:

```
/teaching Create an L3-level exam on POSIX system calls.
Duration: 2h. Students have no Internet access.
```

Claude will ask clarifying questions if needed, then generate all files in your current folder.

**Full step-by-step guide with screenshots, troubleshooting, and examples --> [GETTING_STARTED.md](GETTING_STARTED.md)**

---

## What gets generated

```
my-first-exam/
├── mission.json          # Pedagogical specification (the source of truth)
├── statement.md          # Exam paper given to students (French)
├── statement.en.md       # English companion version
├── rubric.md             # Grading rubric (French)
├── rubric.en.md          # English companion version
├── teacher-notes.md      # Correction outline
├── reference/            # Reference solution and build files
│   ├── solution.c
│   └── Makefile
├── tests/                # Automated test suite
│   └── test-matrix.md
├── quality-report.json   # Coherence validation (pass / review / fail)
├── language-report.json  # Language policy check
└── run-manifest.json     # Run trace for reproducibility
```

---

## All 16 workflows

| Workflow | What it does | Automated |
|---|---|---|
| `create-exam` | Generic exam for any format (written, machine, oral, take-home) | y |
| `java-exam-end-to-end` | Full Java machine exam with executable compile/run gates | y |
| `rust-exam-end-to-end` | Full Rust machine exam with Cargo build/test quality gates | y |
| `cpp-exam-end-to-end` | Full C++ machine exam with CMake reference solution and test gates | y |
| `c-posix-exam-end-to-end` | Full C/POSIX machine exam with reference solution and test suite | y |
| `python-tp-correction-end-to-end` | Grade a Python lab with evidence files and stability benchmark | y |
| `create-course` | Full course: plan, lecture notes, labs, project, assessments | y |
| `create-tp` | Single lab session with datasets, reference solution, and test oracle | y |
| `redesign-existing-course` | Audit and rewrite an existing course | y |
| `evaluate-project` | Grade milestone-based projects with evidence-first protocol | y |
| `evaluate-submissions` | Grade a batch of student submissions | y |
| `reskilling-program-design` | Adapt content for adult learners or professional training | y |
| `create-figures` | Generate pedagogical diagrams (SVG, TikZ, PlantUML, ASCII) | y |
| `validate-exam-production` | Final quality gate before distributing an exam | y |
| `validate-course-production` | Final quality gate before publishing a course | y |
| `benchmark-correction-stability` | Test grading stability across repeated runs | y |

---

## Language policy

| Artifact | Language |
|---|---|
| Statements, rubrics, lectures, feedback | **French** |
| Source code, comments, tests | **English** |
| Companion versions (`.en.md`) | **English** |

Automatically enforced. The primary audience is French-speaking; all code is in English for international reuse.

---

## Supported academic levels

| Code | Corresponds to |
|---|---|
| `L1` | First year undergraduate |
| `L2` | Second year undergraduate |
| `L3` | Third year undergraduate |
| `M1` | First year master's |
| `M2` | Second year master's |
| `professional` | Continuing education / reskilling |

---

## Project structure

```
higher-ed-teaching-agents/
├── orchestrator/         # Entry-point skill loaded by /teaching
├── skills/               # 28 specialist Claude skills (one SKILL.md each)
├── workflows/            # 16 workflows (WORKFLOW.md + workflow-spec.json each)
├── shared/               # Policies: language, grading, quality, reproducibility
├── tools/                # 11 local orchestration/validation tools (no external dependencies)
├── tests/                # Automated test suite (305 tests: unit + integration)
├── examples/             # 5 complete examples + 5 illustrative examples
├── install.sh            # Installs /teaching and /enseignement commands
├── GETTING_STARTED.md    # Beginner guide (English)
└── GETTING_STARTED.fr.md # Beginner guide (French)
```

---

## Current status

This repository is in active construction and currently in public beta.
External PRs are not accepted yet.
Issue reporting may be opened later when the project structure stabilizes.

---

## License

MIT — see [LICENSE](LICENSE).

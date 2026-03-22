# Getting Started — Higher Ed Teaching Agents

> [Version française](GETTING_STARTED.fr.md)

This guide walks you through everything from first install to your first generated exam, with explanations of what is happening at each step.

---

## Table of contents

1. [Prerequisites](#1-prerequisites)
2. [Installation](#2-installation)
3. [Your first request — step by step](#3-your-first-request--step-by-step)
4. [Understanding the output files](#4-understanding-the-output-files)
5. [Reading the validation reports](#5-reading-the-validation-reports)
6. [All 16 workflows with example prompts](#6-all-16-workflows-with-example-prompts)
7. [How to pick the right workflow](#7-how-to-pick-the-right-workflow)
8. [Running validation tools manually](#8-running-validation-tools-manually)
9. [Using the included examples](#9-using-the-included-examples)
10. [Troubleshooting](#10-troubleshooting)
11. [FAQ](#11-faq)

---

## 1. Prerequisites

You need two things installed before you start.

### Claude Code

Claude Code is Anthropic's AI assistant for the terminal. Check if you have it:

```bash
claude --version
```

If you don't, follow the [official installation guide](https://docs.anthropic.com/en/docs/claude-code/getting-started). You will need an Anthropic account.

### Python 3

Check if you have it:

```bash
python3 --version
```

Any version ≥ 3.9 works. No packages to install — the validation tools use the standard library only.

---

## 2. Installation

### Step 1 — Get the project

**Option A — clone with git:**
```bash
git clone https://github.com/alainlebret/claude-agents.git
cd claude-agents/higher-ed-teaching-agents
```

**Option B — download the archive from GitHub, then:**
```bash
mv ~/Downloads/higher-ed-teaching-agents ~/.claude/
```

The project can live anywhere on your machine. `~/.claude/` is recommended because it stays out of your course folders.

### Step 2 — Run the install script (once)

```bash
cd ~/.claude/higher-ed-teaching-agents
bash install.sh
```

This creates two Claude Code slash commands:
- `/teaching` — English interface
- `/enseignement` — French interface (identical functionality)

Both commands are now available in **every Claude Code session, from any folder**. You never need to run the install script again unless you move the project.

> **What the script actually does:** it generates `~/.claude/commands/teaching.md` (and `enseignement.md`) containing the orchestrator prompt with the correct absolute path to your installation. If you move the project folder later, just re-run `bash install.sh`.

### Verify the installation

```bash
claude
```

Then type `/teaching` and press Tab — it should autocomplete. Type `/teaching help` to see the orchestrator describe itself.

---

## 3. Your first request — step by step

### Step 1 — Create a working folder

Claude deposits all generated files in your **current directory**. Create a dedicated folder for each course or exam:

```bash
mkdir -p ~/Documents/teaching/os-exam-l3
cd ~/Documents/teaching/os-exam-l3
```

### Step 2 — Open Claude Code

```bash
claude
```

### Step 3 — Make your request

```
/teaching Create an L3-level exam on POSIX system calls.
Duration: 2 hours. Students have no internet access.
Language: French with English companion versions.
```

**What happens next:**

1. Claude reads the orchestrator prompt (loaded from your installation)
2. It identifies the right workflow (`create-exam`) and the required skills
3. If your request is missing information (level, duration, audience), Claude asks before proceeding
4. It runs the skills in order: frame mission --> design exam --> build rubric --> audit --> validate
5. Files appear in your current folder as each skill completes

The whole process takes 2–5 minutes depending on complexity.

### Step 4 — Review the output

```bash
ls -la
```

You should see `mission.json`, `statement.md`, `rubric.md`, and several other files. Open them in any text editor or Markdown viewer.

---

## 4. Understanding the output files

Every workflow produces a consistent set of files. Here is what each one is for.

### Core artifacts

| File | What it is | Who uses it |
|---|---|---|
| `mission.json` | The pedagogical specification Claude built from your request. Contains level, duration, learning outcomes, constraints. | Source of truth for all other artifacts |
| `statement.md` | The exam/lab document given to students. Written in French. | Students |
| `statement.en.md` | English companion version of the statement. | International students / colleagues |
| `rubric.md` | Grading rubric with criteria, point weights, and partial-credit rules. In French. | Graders |
| `rubric.en.md` | English companion version of the rubric. | International colleagues |
| `teacher-notes.md` | Correction outline, model answers, common mistakes to watch for. | Instructors only |

### Code artifacts (machine exams and labs)

| File | What it is |
|---|---|
| `reference/` | Reference solution — complete, buildable code that solves the exam problem |
| `reference/Makefile` | Build instructions for the reference solution |
| `reference/BUILD.md` | How to compile and run the reference solution |
| `tests/test-matrix.md` | Test plan covering nominal, edge, and error cases |
| `data/` | Synthetic input datasets (generated by `dataset-and-input-factory`) |

### Validation artifacts

| File | What it is | How to read it |
|---|---|---|
| `quality-report.json` | Programmatic check: are all expected files present and coherent? | See section 5 |
| `language-report.json` | Language policy check: are artifacts in the right language? | See section 5 |
| `run-manifest.json` | Audit trail: which skills ran, which artifacts were produced, when | For traceability |
| `execution-plan.json` | The skill execution plan Claude followed | For debugging |

### Grading artifacts (evaluation workflows)

| File | What it is |
|---|---|
| `scores.json` | Final scores per student or group |
| `evidence/` | Per-student evidence files justifying each score |
| `feedback/` | Personalised feedback text per student (when generated) |
| `benchmark-case.json` | Fixed grading scenario used to verify grading stability |
| `benchmark-report.json` | Results of stability benchmark runs |

---

## 5. Reading the validation reports

After every run, Claude automatically checks what it produced. Two reports are generated.

### `quality-report.json`

Checks that all expected artifacts are present and internally consistent.

```json
{
  "overall_status": "pass",
  "programmatic_checks": [
    { "id": "PC-ARTIFACTS", "status": "pass", "note": "All expected artifacts present." }
  ]
}
```

| `overall_status` | Meaning | What to do |
|---|---|---|
| `pass` | Everything is present and coherent | Nothing — you're done |
| `review` | Something needs human attention | Read the `note` fields in `programmatic_checks` |
| `fail` | A blocking problem was detected | Fix the issue and re-run the workflow |

### `language-report.json`

Checks that artifacts are in the correct language (French for pedagogical content, English for code).

```json
{
  "overall_status": "pass",
  "checks": [
    { "artifact": "statement.md", "expected_language": "fr", "detected_language": "fr", "status": "pass" },
    { "artifact": "rubric.md",    "expected_language": "fr", "detected_language": "fr", "status": "pass" }
  ]
}
```

A strict terminology rule is also applied on French artifacts: pedagogical Anglicisms (for example `Rubric`, `Learning Outcomes`) trigger `status: "fail"` with suggested replacements (`barème`, `objectifs d'apprentissage`).

A `status: "review"` on a check means the language detector found ambiguous, mixed, or inconsistent signals. Open the file and verify manually. The detector uses distinctive linguistic features, so short files may return `"unknown"`, which is treated as `"review"` and should be checked.

---

## 6. All 16 workflows with example prompts

### Create an exam

**Workflow:** `create-exam`
Covers all formats: written, machine, take-home, oral.

```
/teaching Create an L3 written exam on binary trees and hash tables.
Duration: 2h. 3 questions: theory, trace, implementation in C.
```

```
/teaching Create an M1 take-home exam on concurrent programming.
Students have 48h. Groups of 1. No external libraries.
```

---

### C/POSIX machine exam (full package)

**Workflow:** `c-posix-exam-end-to-end`
Produces a self-contained package: statement, rubric, reference solution, Makefile, and test suite.

```
/teaching Create a C/POSIX machine exam on process supervision.
M1 level. 3h. Students implement a supervisor managing child processes using signals and pipes.
```

---

### C++ machine exam (full package)

**Workflow:** `cpp-exam-end-to-end`
Produces a self-contained C++ package: statement, rubric, reference solution, CMake setup, and test suite.

```
/teaching Create a C++17 machine exam on task scheduling.
M1 level. 3h. Students implement a scheduler with priority queue logic, memory-safety constraints, and edge-case handling.
```

---

### Java machine exam (full package)

**Workflow:** `java-exam-end-to-end`
Produces a self-contained Java package: statement, rubric, reference solution, build structure, and test matrix.

```
/teaching Create a Java 21 machine exam on concurrency.
M1 level. 3h. Students implement a worker pool with timeouts, error handling, and reproducible tests.
```

---

### Rust machine exam (full package)

**Workflow:** `rust-exam-end-to-end`
Produces a self-contained Rust package: statement, rubric, Cargo reference solution, and test matrix.

```
/teaching Create a Rust machine exam on CSV stream processing.
M1 level. 3h. Students implement an aggregator with strict typing, robust error handling, and measurable performance.
```

---

### Grade a Python lab (with stability check)

**Workflow:** `python-tp-correction-end-to-end`
For correcting an existing lab — bring your `statement.md`, `rubric.md`, and student files.

```
/teaching Grade the Python lab submissions in this folder.
Use the rubric.md and statement.md already here.
Run a benchmark to check grading is stable.
```

---

### Create a full course

**Workflow:** `create-course`
Generates a course plan, session notes, labs, project spec, and summative assessment.

```
/teaching Create an L2 course on data structures: linked lists, trees, hash tables.
12 lectures of 1.5h each, 6 lab sessions of 3h each, one semester project.
Level: L2. Prerequisites: Python basics.
```

---

### Design a lab session

**Workflow:** `create-tp`
Produces the lab spec, synthetic test data, reference solution, test oracle, and grading rubric.

```
/teaching Design an L3 lab on SQL window functions.
Duration: 3h. PostgreSQL. Students work individually.
Provide realistic datasets and automated correction.
```

```
/teaching Create a 4h M1 lab on POSIX threads and mutexes.
Include edge-case inputs, a reference solution, and a test matrix.
```

---

### Redesign an existing course

**Workflow:** `redesign-existing-course`
Audits your existing materials and produces a structured critique and revised version.

```
/teaching Audit and redesign the attached L3 networks course.
Main issues: progression is too fast in weeks 3-4,
socket programming section has errors, workload is too high.
```

---

### Evaluate a student project

**Workflow:** `evaluate-project`
Evidence-first grading for milestone-based or capstone projects.

```
/teaching Grade the M1 OS project submissions in this folder.
Each group submitted a tar.gz. The rubric.md is already here.
Apply the non-double-penalty rule.
```

---

### Grade a batch of submissions

**Workflow:** `evaluate-submissions`
For practical assignments, labs, or short projects — not just machine exams.

```
/teaching Grade the Python assignments in submissions/.
Use the rubric.md here. Produce a scores.json and per-student feedback.
```

---

### Design a professional reskilling program

**Workflow:** `reskilling-program-design`
Adapts academic content for adult learners, continuing education, or career changers.

```
/teaching Design a 5-day professional bootcamp on Python for data engineers.
Target: junior developers transitioning from Java. Mix of lectures and hands-on labs.
Emphasise practical tooling (pandas, SQL, REST APIs).
```

---

### Create pedagogical figures

**Workflow:** `create-figures`
Detects what diagrams are needed and generates them in SVG, TikZ, PlantUML, or ASCII.

```
/teaching Generate the figures needed for the memory management lecture.
Include: virtual address space diagram, page table walk, TLB hit/miss flow.
Format: TikZ (for LaTeX slides).
```

---

### Validate an exam before distribution

**Workflow:** `validate-exam-production`
Final quality gate — run this before handing the exam to students.

```
/teaching Validate this exam package before I distribute it.
Check the statement, rubric, and reference solution for errors and coherence.
```

---

### Validate a course before publication

**Workflow:** `validate-course-production`
Final quality gate — run this before publishing course materials.

```
/teaching Validate this course package before I upload it to the LMS.
Check workload, learning outcome alignment, and language consistency.
```

---

### Benchmark grading stability

**Workflow:** `benchmark-correction-stability`
Verifies that automated grading produces the same scores across multiple runs.

```
/teaching Run a stability benchmark on the grading setup in this folder.
Use the benchmark-case.json. Accept a maximum score delta of 1 point.
```

---

## 7. How to pick the right workflow

```
Are you creating something new?
├── An exam                          --> create-exam (generic)
│                                      or c-posix-exam-end-to-end (C/POSIX)
│                                      or cpp-exam-end-to-end (C++)
│                                      or java-exam-end-to-end (Java)
│                                      or rust-exam-end-to-end (Rust)
├── A lab session                    --> create-tp
├── A full course                    --> create-course
├── A semester project               --> create-course (includes project)
├── A reskilling / bootcamp program  --> reskilling-program-design
└── Figures / diagrams only          --> create-figures

Are you evaluating student work?
├── Lab submissions                  --> evaluate-submissions
│                                      or python-tp-correction-end-to-end (Python)
└── Milestone-based projects         --> evaluate-project

Are you improving existing material?
└── Course audit and rewrite         --> redesign-existing-course

Are you validating before publishing?
├── An exam                          --> validate-exam-production
├── A course                         --> validate-course-production
└── Grading stability                --> benchmark-correction-stability
```

---

## 8. Running validation tools manually

The 11 Python tools in `tools/` can be run independently for debugging or scripting.

### Validate a `mission.json`

```bash
python3 ~/.claude/higher-ed-teaching-agents/tools/validate_mission.py \
  --mission ./mission.json
```

### Validate any other artifact (new)

The `validate_artifact.py` tool checks `workflow-spec.json`, `execution-plan.json`, `run-manifest.json`, and `quality-report.json` against their schemas, including verifying that all referenced skills actually exist.

```bash
# Auto-detect type from filename
python3 ~/.claude/higher-ed-teaching-agents/tools/validate_artifact.py \
  --file ./quality-report.json

# Explicit type + save report to file
python3 ~/.claude/higher-ed-teaching-agents/tools/validate_artifact.py \
  --file ./run-manifest.json \
  --type run-manifest \
  --output ./validation-report.json
```

### Run a full workflow manually (without Claude)

Useful for CI or scripting:

```bash
python3 ~/.claude/higher-ed-teaching-agents/tools/run_workflow.py \
  --workflow create-exam \
  --example ~/Documents/teaching/my-exam \
  --simulate-run-dir
```

This runs the core pipeline: validate mission --> validate workflow spec --> build execution plan --> quality gate --> language check --> finalize manifest.
With `--simulate-run-dir`, it then adds: simulate run --> render final report.

### Individual tool reference

| Tool | What it does |
|---|---|
| `validate_mission.py` | Pre-flight check on `mission.json` |
| `validate_artifact.py` | Schema check on workflow-spec, execution-plan, run-manifest, quality-report |
| `build_execution_plan.py` | Generates `execution-plan.json` from a workflow spec and mission |
| `finalize_run.py` | Generates `run-manifest.json` from what was actually produced |
| `check_quality_gate.py` | Checks artifact presence and coherence |
| `check_language_policy.py` | Checks language policy compliance |
| `simulate_multi_agent_run.py` | Creates an isolated run directory with logs |
| `render_final_report.py` | Generates a human-readable `final-report.md` from a run directory |
| `route_workflow.py` | Scores and selects the best workflow for a free-text request; emits `routing-decision.json` |
| `check_academic_integrity.py` | Multi-signal similarity analysis across student submissions; emits cluster report |
| `run_workflow.py` | Orchestrates all of the above in one command |

`run_workflow.py` accepts `--request "your natural language request"` or `--request-file request.txt` to invoke `route_workflow.py` automatically and select the right workflow before running it.

---

## 9. Using the included examples

The project ships with 10 examples:
- 5 complete, fully runnable examples (linked to executable workflows)
- 5 illustrative examples (partial, for structure guidance)

The complete examples are the best way to understand what a finished package looks like.

### `examples/c-posix-exam`

A complete M1-level C/POSIX machine exam on process supervision:
- `mission.json` — pedagogical spec
- `statement.md` / `statement.en.md` — bilingual exam paper
- `rubric.md` / `rubric.en.md` — bilingual grading rubric
- `reference/` — reference solution in C with Makefile
- `tests/` — test matrix
- `runs/` — three timestamped run traces showing what the pipeline produces

**Run it yourself:**
```bash
cd ~/.claude/higher-ed-teaching-agents/examples/c-posix-exam
bash run_example.sh
```

### `examples/python-tp-correction`

A complete L3 Python lab correction run with evidence and benchmark data.

**Run it yourself:**
```bash
cd ~/.claude/higher-ed-teaching-agents/examples/python-tp-correction
python3 ../../tools/run_workflow.py \
  --workflow python-tp-correction-end-to-end \
  --example . \
  --simulate-run-dir
```

### `examples/cpp-exam`

A complete C++ machine exam with a reference solution (`reference/CMakeLists.txt`) and test matrix.

**Run it yourself:**
```bash
cd ~/.claude/higher-ed-teaching-agents/examples/cpp-exam
python3 ../../tools/run_workflow.py \
  --workflow cpp-exam-end-to-end \
  --example . \
  --simulate-run-dir
```

### `examples/java-exam`

A complete Java machine exam with a reference solution and test matrix.

**Run it yourself:**
```bash
cd ~/.claude/higher-ed-teaching-agents/examples/java-exam
python3 ../../tools/run_workflow.py \
  --workflow java-exam-end-to-end \
  --example . \
  --simulate-run-dir
```

### `examples/rust-exam`

A complete Rust machine exam with a Cargo reference project and test matrix.

**Run it yourself:**
```bash
cd ~/.claude/higher-ed-teaching-agents/examples/rust-exam
python3 ../../tools/run_workflow.py \
  --workflow rust-exam-end-to-end \
  --example . \
  --simulate-run-dir
```

### Illustrative examples (not fully runnable end-to-end)

- `examples/python-course`
- `examples/java-project`
- `examples/cybersecurity-project`
- `examples/embedded-systems-lab`
- `examples/sql-lab`

### Using an example as a template

Copy an example into your working folder and adapt `mission.json`:

```bash
cp -r ~/.claude/higher-ed-teaching-agents/examples/c-posix-exam ~/Documents/teaching/my-exam
cd ~/Documents/teaching/my-exam
# Edit mission.json to match your actual exam topic
claude
/teaching I've adapted the mission.json — regenerate all artifacts for this new exam topic.
```

---

## 10. Troubleshooting

### `/teaching` command not found

Re-run the install script:
```bash
cd ~/.claude/higher-ed-teaching-agents
bash install.sh
```
Then restart Claude Code.

### Claude asks for information I already provided

Include all key details in your first message: level, duration, topic, format, constraints. Example of a complete request:

```
/teaching Create an M1 machine exam on POSIX signals and pipes.
Duration: 3h. Language: French with English companion.
Students may use man pages but no internet. Groups of 1.
```

### `run_workflow.py` fails with "Missing workflow spec"

The workflow you named doesn't have a `workflow-spec.json`. Check the available workflows:
```bash
ls ~/.claude/higher-ed-teaching-agents/workflows/
```

### `validate_mission.py` reports errors

Read the error messages — they are specific. Common issues:

| Error | Fix |
|---|---|
| `Required field 'level' is missing` | Add `"level": "L3"` (or M1, M2, etc.) to `mission.json` |
| `learning_outcomes is empty` | Add at least one observable learning outcome |
| `'evaluation_mode' is not a standard value` | Use one of: `machine exam`, `written exam`, `tp`, `project`, `oral`, `take-home`, `quiz` |
| `Vague verb in learning_outcomes` | Replace "understand" with "implement", "configure", "analyse", etc. |

### Quality report shows `"status": "review"`

Open `quality-report.json` and read the `note` field of each check. The most common cause is a missing artifact — Claude may not have produced a file it was expected to. Ask Claude to regenerate the missing artifact:

```
/teaching The quality report shows quality-report.json is missing. Please generate it.
```

### Language report shows `"status": "review"`

Open `language-report.json` to see which artifact triggered the warning, then open that file and check manually. The detector is heuristic: a `"detected_language": "unknown"` on a short file triggers `"review"` by design.

### Language report shows `"status": "fail"`

A forbidden term was found in an artifact expected to be French (for example `Rubric`, `Learning Outcomes`). Replace these terms with the French equivalents (`barème`, `objectifs d'apprentissage`), then rerun.

### Files were generated in the wrong folder

Always `cd` into your working folder **before** running `claude`. Claude deposits files in the current directory.

---

## 11. FAQ

**Do I need to understand the skills and workflows to use this?**
No. Just use `/teaching` with a plain-language description. The orchestrator picks the right workflow automatically. The skills and workflow details are for contributors and advanced users.

**Can I customise the output — for example, change the grading scale?**
Yes — edit `mission.json` before or during the run and re-ask Claude to regenerate specific artifacts. The mission file is the source of truth; changing it propagates to everything else.

**Can I use this for a language other than French?**
The default policy is French for pedagogical content / English for code. You can override this by specifying the language explicitly in your request:
```
/teaching Create an English-only L3 exam on networking. No French version needed.
```

**What if I want to run only part of a workflow — just the rubric, for example?**
Ask Claude directly:
```
/teaching I already have a statement.md. Just build me a grading rubric for it.
```
The orchestrator will invoke only `rubric-builder` without running the full workflow.

**Can I use the tools without Claude Code — for example in a CI pipeline?**
Yes. `run_workflow.py` drives the full Python validation pipeline without Claude. It validates mission, validates workflow spec, builds the execution plan, checks quality, checks language, then finalizes the run manifest — all from the command line. With `--simulate-run-dir`, it also renders a final report.

**What is `mission.json` and should I edit it?**
`mission.json` is the pedagogical specification Claude builds from your request. It captures level, duration, learning outcomes, constraints, and language settings. Claude reads it before generating any artifact. You can edit it to fine-tune parameters, then ask Claude to regenerate.

**Where do the runs in `runs/` come from?**
Each `--simulate-run-dir` invocation of `run_workflow.py` creates an isolated timestamped directory `runs/RUN-<WORKFLOW>-<TIMESTAMP>-<UUID>/` containing a complete snapshot of what was produced and the full step log. This is for traceability and audit — you can always reconstruct what happened.

**I moved the project folder. Do I need to reinstall?**
Yes — run `bash install.sh` again from the new location. The install script embeds the absolute path.

---

## Where to go next

- **See complete examples** --> [`examples/c-posix-exam/`](examples/c-posix-exam/), [`examples/python-tp-correction/`](examples/python-tp-correction/), [`examples/cpp-exam/`](examples/cpp-exam/), [`examples/java-exam/`](examples/java-exam/), [`examples/rust-exam/`](examples/rust-exam/)
- **Browse available skills** --> [`skills/`](skills/) — each has a `SKILL.md` describing what it does
- **Browse available workflows** --> [`workflows/`](workflows/) — each has a `WORKFLOW.md` and a `workflow-spec.json`
- **Understand the governance policies** --> [`shared/`](shared/)

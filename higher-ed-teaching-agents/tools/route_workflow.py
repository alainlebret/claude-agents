#!/usr/bin/env python3
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in", "into",
    "is", "it", "of", "on", "or", "that", "the", "to", "with", "without",
    "un", "une", "des", "de", "du", "la", "le", "les", "et", "ou", "pour",
}

KEYWORDS_BY_WORKFLOW = {
    "create-exam": {"exam", "examen", "assessment", "quiz", "oral", "take-home", "written"},
    "java-exam-end-to-end": {"java", "jvm", "maven", "gradle"},
    "rust-exam-end-to-end": {"rust", "cargo"},
    "cpp-exam-end-to-end": {"c++", "cpp", "cmake"},
    "c-posix-exam-end-to-end": {"posix", "fork", "pipe", "signal", "pthread"},
    "python-tp-correction-end-to-end": {"python", "tp", "lab", "correction", "grading"},
    "create-course": {"course", "cours", "lecture", "syllabus", "semester"},
    "create-tp": {"tp", "lab", "practical", "exercise"},
    "redesign-existing-course": {"redesign", "refactor", "revise", "update", "modernize"},
    "evaluate-project": {"project", "milestone", "deliverable"},
    "evaluate-submissions": {"grade", "grading", "evaluate", "submission", "copies"},
    "reskilling-program-design": {"reskilling", "upskilling", "professional", "workforce"},
    "create-figures": {"figure", "diagram", "svg", "tikz", "plantuml", "ascii"},
    "validate-exam-production": {"validate", "validation", "go-no-go", "preflight", "release", "exam"},
    "validate-course-production": {"validate", "validation", "go-no-go", "preflight", "release", "course"},
    "benchmark-correction-stability": {"benchmark", "stability", "drift", "regression", "repeatability"},
}

INTENT_KEYWORDS = {
    "create": {"create", "build", "design", "generate", "draft", "write"},
    "redesign": {"redesign", "revise", "modernize", "rework"},
    "evaluate": {"evaluate", "grade", "correct", "assess"},
    "validate": {"validate", "verify", "audit", "quality-gate", "quality"},
    "benchmark": {"benchmark", "stability", "drift", "regression"},
}


def tokenize(text: str) -> set[str]:
    tokens = set(re.findall(r"[a-z0-9\-\+]+", text.lower()))
    return {t for t in tokens if t not in STOPWORDS}


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"File not found: {path}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {path}: {exc}")


def workflow_intent_hint(workflow_id: str) -> str:
    if workflow_id.startswith("create-"):
        return "create"
    if workflow_id.startswith("redesign-"):
        return "redesign"
    if workflow_id.startswith("evaluate-") or "correction" in workflow_id:
        return "evaluate"
    if workflow_id.startswith("validate-"):
        return "validate"
    if workflow_id.startswith("benchmark-"):
        return "benchmark"
    return ""


def score_workflow(workflow_id: str, spec: dict, req_text: str, req_tokens: set[str]) -> tuple[int, list[str]]:
    score = 0
    reasons = []

    profile_text = " ".join([
        workflow_id,
        str(spec.get("description", "")),
        " ".join(spec.get("artifacts_expected", [])),
    ]).lower()
    profile_tokens = tokenize(profile_text)

    overlap = sorted(req_tokens.intersection(profile_tokens))
    if overlap:
        score += min(len(overlap), 20) * 2
        reasons.append(f"token-overlap:{','.join(overlap[:8])}")

    if workflow_id in req_text:
        score += 30
        reasons.append("exact-workflow-id")

    for kw in KEYWORDS_BY_WORKFLOW.get(workflow_id, set()):
        if " " in kw:
            matched = kw in req_text
        else:
            matched = kw in req_tokens
        if matched:
            score += 6
            reasons.append(f"keyword:{kw}")

    hint = workflow_intent_hint(workflow_id)
    if hint:
        for kw in INTENT_KEYWORDS[hint]:
            if kw in req_text:
                score += 4
                reasons.append(f"intent:{hint}:{kw}")
                break

    # Penalize clearly mismatched domains for specialized exam workflows.
    if "exam" in workflow_id and ("course" in req_text or "lecture" in req_text):
        score -= 4
    if "create-course" == workflow_id and ("exam" in req_text or "grading" in req_text):
        score -= 3

    # Bias toward specialized exam workflows when explicit toolchain/language signals are present.
    specialized_exam_signal = {"java", "rust", "cargo", "cmake", "cpp", "c++", "posix", "fork", "pipe"}
    if workflow_id == "create-exam" and req_tokens.intersection(specialized_exam_signal):
        score -= 6
        reasons.append("penalty:generic-vs-specialized-exam")

    return score, reasons


def evaluate_skip_conditions(skip_conditions: dict, workdir: Path, mission_path: Path | None) -> list[str]:
    applied = []
    if not skip_conditions:
        return applied

    mission_ok = False
    if mission_path and mission_path.exists():
        try:
            mission = load_json(mission_path)
            mission_ok = all(mission.get(k) not in (None, "", [], {}) for k in ("title", "level", "duration"))
        except SystemExit:
            mission_ok = False

    for skill, condition in skip_conditions.items():
        low = str(condition).lower()
        if "mission.json" in low and "exists" in low and mission_ok:
            applied.append(skill)
            continue
        if "already exists" in low:
            # Generic fallback: if any referenced .json file exists, allow skip.
            refs = re.findall(r"[a-z0-9\-_/]+\.json", low)
            if refs and all((workdir / ref).exists() for ref in refs):
                applied.append(skill)
    return sorted(applied)


def trigger_applies(skill: str, trigger: str, request_text: str, mission: dict, ambiguity: bool) -> bool:
    low = trigger.lower()
    req = request_text.lower()

    if not trigger.strip():
        return False

    if skill in req:
        return True

    if skill == "workflow-router":
        return ambiguity

    if skill == "cost-time-optimizer":
        return any(k in req for k in ("fast", "quick", "latency", "token", "budget", "cost"))

    if skill == "semantic-consistency-auditor":
        return any(k in req for k in ("consistency", "coherence", "alignment", "fairness"))

    if skill == "lms-exporter":
        return any(k in req for k in ("lms", "moodle", "canvas", "import", "export package"))

    if skill == "privacy-guard":
        return any(k in req for k in ("privacy", "gdpr", "anonym", "pii", "personal data", "sensitive"))

    if skill == "feedback-personalizer":
        return any(k in req for k in ("feedback", "per-student", "individual comments", "commentaires"))

    if skill == "academic-integrity-forensics":
        return any(k in req for k in (
            "plagiarism", "collusion", "cheat", "integrity", "academic integrity", "copying", "forensics"
        ))

    if skill == "regression-benchmark-orchestrator":
        return any(k in req for k in ("benchmark", "regression", "drift", "stability", "compare versions"))

    if skill == "ci-release-maintainer":
        return any(k in req for k in ("ci", "release", "changelog", "publish", "versioning"))

    if "language_mode is 'primary-with-secondary-companions'" in low:
        return mission.get("language_mode") == "primary-with-secondary-companions"

    if "evaluation_mode is 'machine exam'" in low:
        eval_mode = str(mission.get("evaluation_mode", mission.get("format", ""))).lower()
        return eval_mode == "machine exam"

    if "run as last step" in low or "last step" in low:
        return True

    if "run as first step" in low or "first step" in low:
        return True

    if "when" in low:
        # Conservative default for conditional triggers.
        return False

    return True


def confidence_from_scores(top: int, second: int) -> str:
    gap = top - second
    if top >= 20 and gap >= 4:
        return "high"
    if top >= 10 and gap >= 2:
        return "medium"
    return "low"


def main():
    parser = argparse.ArgumentParser(description="Route a request to the most relevant workflow-spec and emit routing-decision.json.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--request", help="Instructor request text")
    group.add_argument("--request-file", help="Path to a text file containing the request")
    parser.add_argument("--workflows-root", default=str(ROOT / "workflows"), help="Directory containing workflow subdirectories")
    parser.add_argument("--mission", help="Optional mission.json path")
    parser.add_argument("--workdir", default=".", help="Working directory used to evaluate skip conditions")
    parser.add_argument("--output", required=True, help="Output routing-decision.json path")
    parser.add_argument("--top-k", type=int, default=5, help="Number of ranked candidates to include (default: 5)")
    args = parser.parse_args()

    if args.request_file:
        request_text = Path(args.request_file).read_text(encoding="utf-8")
    else:
        request_text = args.request or ""

    request_text = request_text.strip()
    if not request_text:
        raise SystemExit("Request text is empty. Provide --request or a non-empty --request-file.")

    workflows_root = Path(args.workflows_root).resolve()
    if not workflows_root.exists():
        raise SystemExit(f"Workflows directory not found: {workflows_root}")

    mission = {}
    mission_path = Path(args.mission).resolve() if args.mission else None
    if mission_path:
        mission = load_json(mission_path)

    req_low = request_text.lower()
    req_tokens = tokenize(req_low)

    candidates = []
    for spec_path in sorted(workflows_root.glob("*/workflow-spec.json")):
        spec = load_json(spec_path)
        workflow_id = spec.get("workflow_id")
        if not workflow_id:
            continue
        score, reasons = score_workflow(workflow_id, spec, req_low, req_tokens)
        candidates.append({
            "workflow_id": workflow_id,
            "score": score,
            "reasons": reasons,
            "spec_path": str(spec_path),
            "spec": spec,
        })

    if not candidates:
        raise SystemExit(f"No workflow-spec.json found under {workflows_root}")

    ranked = sorted(candidates, key=lambda c: (-c["score"], c["workflow_id"]))
    selected = ranked[0]
    second = ranked[1] if len(ranked) > 1 else None

    top_score = selected["score"]
    second_score = second["score"] if second else -999
    confidence = confidence_from_scores(top_score, second_score)
    ambiguity = second is not None and (top_score - second_score) <= 1
    human_confirmation_required = confidence == "low" or ambiguity

    selected_spec = selected["spec"]
    workdir = Path(args.workdir).resolve()
    skip_conditions_applied = evaluate_skip_conditions(
        selected_spec.get("skip_conditions", {}),
        workdir=workdir,
        mission_path=mission_path,
    )

    optional_selected = []
    optional_extensions = selected_spec.get("optional_extensions", {})

    skills_root = ROOT / "skills"
    if skills_root.exists():
        known_skills = {d.name for d in skills_root.iterdir() if d.is_dir()}
        unknown_ext = set(optional_extensions) - known_skills
        if unknown_ext:
            print(f"Warning: optional_extensions references unknown skill(s): {sorted(unknown_ext)}", file=sys.stderr)

    for skill in selected_spec.get("optional_skills", []):
        trigger = optional_extensions.get(skill, "")
        if trigger_applies(skill, trigger, req_low, mission, ambiguity):
            optional_selected.append(skill)

    candidate_out = []
    for c in ranked[: max(args.top_k, 1)]:
        candidate_out.append({
            "workflow_id": c["workflow_id"],
            "score": c["score"],
            "reasons": c["reasons"][:8],
        })

    result = {
        "request_summary": request_text[:300],
        "candidate_workflows": candidate_out,
        "selected_workflow": selected["workflow_id"],
        "selected_reason": "; ".join(selected["reasons"][:8]) if selected["reasons"] else "best-ranked candidate by deterministic scoring",
        "confidence": confidence,
        "required_skills": selected_spec.get("required_skills", []),
        "optional_skills_selected": sorted(optional_selected),
        "skip_conditions_applied": skip_conditions_applied,
        "human_confirmation_required": human_confirmation_required,
        "fallback_workflow": second["workflow_id"] if second else None,
    }

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()

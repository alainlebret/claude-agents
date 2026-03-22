import json
from pathlib import Path
from unittest.mock import patch

from route_workflow import main


def write_json(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def make_workflow(path: Path, workflow_id: str, description: str, optional_extensions=None):
    write_json(path / "workflow-spec.json", {
        "workflow_id": workflow_id,
        "description": description,
        "required_skills": ["pedagogical-mission-framer"],
        "optional_skills": ["workflow-router", "cost-time-optimizer"],
        "execution_order": ["pedagogical-mission-framer"],
        "optional_extensions": optional_extensions or {
            "workflow-router": "Run as orchestration pre-step when multiple workflows could match the request.",
            "cost-time-optimizer": "Run after workflow selection and before heavy generation when latency/token budget constraints are explicit.",
        },
        "artifacts_expected": ["mission.json", "quality-report.json"],
    })


def test_selects_java_exam_workflow(tmp_path):
    workflows = tmp_path / "workflows"
    make_workflow(workflows / "create-exam", "create-exam", "Generic exam creation workflow")
    make_workflow(workflows / "java-exam-end-to-end", "java-exam-end-to-end", "Java machine exam workflow")

    out = tmp_path / "routing-decision.json"
    with patch("sys.argv", [
        "route_workflow",
        "--request", "Create a Java machine exam with compile/run checks",
        "--workflows-root", str(workflows),
        "--output", str(out),
    ]):
        main()

    result = json.loads(out.read_text(encoding="utf-8"))
    assert result["selected_workflow"] == "java-exam-end-to-end"
    assert result["fallback_workflow"] == "create-exam"


def test_marks_ambiguity_for_generic_request(tmp_path):
    workflows = tmp_path / "workflows"
    make_workflow(workflows / "create-course", "create-course", "Create a full course")
    make_workflow(workflows / "create-exam", "create-exam", "Create an exam")

    out = tmp_path / "routing-decision.json"
    with patch("sys.argv", [
        "route_workflow",
        "--request", "I need help for teaching materials",
        "--workflows-root", str(workflows),
        "--output", str(out),
    ]):
        main()

    result = json.loads(out.read_text(encoding="utf-8"))
    assert result["human_confirmation_required"] is True
    assert result["confidence"] == "low"


def test_skip_conditions_applied_when_mission_exists(tmp_path):
    workflows = tmp_path / "workflows"
    write_json(workflows / "create-exam" / "workflow-spec.json", {
        "workflow_id": "create-exam",
        "description": "Generic exam creation",
        "required_skills": ["pedagogical-mission-framer"],
        "optional_skills": ["pedagogical-mission-framer"],
        "execution_order": ["pedagogical-mission-framer"],
        "optional_extensions": {
            "pedagogical-mission-framer": "Skip if mission.json exists and has required fields",
        },
        "skip_conditions": {
            "pedagogical-mission-framer": "Skip if mission.json exists and has required fields",
        },
        "artifacts_expected": ["mission.json"],
    })

    mission_path = tmp_path / "mission.json"
    write_json(mission_path, {"title": "Test Exam", "level": "M1", "duration": "2h"})

    out = tmp_path / "routing-decision.json"
    with patch("sys.argv", [
        "route_workflow",
        "--request", "Create an exam",
        "--workflows-root", str(workflows),
        "--output", str(out),
        "--mission", str(mission_path),
        "--workdir", str(tmp_path),
    ]):
        main()

    result = json.loads(out.read_text(encoding="utf-8"))
    assert "pedagogical-mission-framer" in result["skip_conditions_applied"]


def test_optional_extensions_triggered_by_request_keywords(tmp_path):
    workflows = tmp_path / "workflows"
    write_json(workflows / "evaluate-submissions" / "workflow-spec.json", {
        "workflow_id": "evaluate-submissions",
        "description": "Evaluate student submissions",
        "required_skills": ["submission-evaluator"],
        "optional_skills": ["academic-integrity-forensics", "cost-time-optimizer"],
        "execution_order": ["submission-evaluator"],
        "optional_extensions": {
            "academic-integrity-forensics": "Run when plagiarism detection or collusion check is requested.",
            "cost-time-optimizer": "Run when latency/token budget constraints are explicit.",
        },
        "artifacts_expected": ["quality-report.json"],
    })

    out = tmp_path / "routing-decision.json"
    with patch("sys.argv", [
        "route_workflow",
        "--request", "Grade submissions and check for plagiarism",
        "--workflows-root", str(workflows),
        "--output", str(out),
    ]):
        main()

    result = json.loads(out.read_text(encoding="utf-8"))
    assert "academic-integrity-forensics" in result["optional_skills_selected"]
    assert "cost-time-optimizer" not in result["optional_skills_selected"]


def test_exact_workflow_id_in_request_scores_highest(tmp_path):
    workflows = tmp_path / "workflows"
    make_workflow(workflows / "create-exam", "create-exam", "Generic exam creation")
    make_workflow(workflows / "create-course", "create-course", "Full course creation")

    out = tmp_path / "routing-decision.json"
    with patch("sys.argv", [
        "route_workflow",
        "--request", "run create-exam for my students",
        "--workflows-root", str(workflows),
        "--output", str(out),
    ]):
        main()

    result = json.loads(out.read_text(encoding="utf-8"))
    assert result["selected_workflow"] == "create-exam"
    assert "exact-workflow-id" in result["selected_reason"]


def test_single_workflow_fallback_is_none(tmp_path):
    workflows = tmp_path / "workflows"
    make_workflow(workflows / "create-exam", "create-exam", "Generic exam creation")

    out = tmp_path / "routing-decision.json"
    with patch("sys.argv", [
        "route_workflow",
        "--request", "Create an exam",
        "--workflows-root", str(workflows),
        "--output", str(out),
    ]):
        main()

    result = json.loads(out.read_text(encoding="utf-8"))
    assert result["fallback_workflow"] is None


def test_top_k_limits_candidate_list(tmp_path):
    workflows = tmp_path / "workflows"
    for wf_id in ("create-exam", "create-course", "evaluate-submissions", "create-tp"):
        make_workflow(workflows / wf_id, wf_id, f"{wf_id} workflow")

    out = tmp_path / "routing-decision.json"
    with patch("sys.argv", [
        "route_workflow",
        "--request", "Create something for teaching",
        "--workflows-root", str(workflows),
        "--output", str(out),
        "--top-k", "2",
    ]):
        main()

    result = json.loads(out.read_text(encoding="utf-8"))
    assert len(result["candidate_workflows"]) == 2


def test_request_from_file(tmp_path):
    workflows = tmp_path / "workflows"
    make_workflow(workflows / "create-exam", "create-exam", "Generic exam")
    make_workflow(workflows / "create-course", "create-course", "Full course")

    request_file = tmp_path / "req.txt"
    request_file.write_text("Create a Java machine exam", encoding="utf-8")

    out = tmp_path / "routing-decision.json"
    with patch("sys.argv", [
        "route_workflow",
        "--request-file", str(request_file),
        "--workflows-root", str(workflows),
        "--output", str(out),
    ]):
        main()

    result = json.loads(out.read_text(encoding="utf-8"))
    assert result["selected_workflow"] in {"create-exam", "create-course"}
    assert out.exists()


def test_high_confidence_for_clear_winner(tmp_path):
    workflows = tmp_path / "workflows"
    make_workflow(
        workflows / "benchmark-correction-stability",
        "benchmark-correction-stability",
        "Benchmark grading stability and regression testing",
    )
    make_workflow(workflows / "create-course", "create-course", "Full course creation")

    out = tmp_path / "routing-decision.json"
    with patch("sys.argv", [
        "route_workflow",
        "--request", "Run a benchmark stability regression test",
        "--workflows-root", str(workflows),
        "--output", str(out),
    ]):
        main()

    result = json.loads(out.read_text(encoding="utf-8"))
    assert result["selected_workflow"] == "benchmark-correction-stability"
    assert result["confidence"] in {"high", "medium"}


import json
import pytest
from pathlib import Path
from unittest.mock import patch

from build_execution_plan import main


def write_json(path: Path, data: dict):
    path.write_text(json.dumps(data), encoding="utf-8")


MINIMAL_SPEC = {
    "workflow_id": "test-wf",
    "execution_order": ["exam-and-assessment-designer"],
    "artifacts_expected": ["statement.md", "quality-report.json"],
    "quality_gates": [],
    "human_review_required_if": [],
}

MINIMAL_MISSION = {"title": "Test Exam", "level": "M1", "duration": "2h"}


def run_build(tmp_path, spec=None, mission=None):
    spec_file = tmp_path / "workflow-spec.json"
    mission_file = tmp_path / "mission.json"
    output_file = tmp_path / "execution-plan.json"
    write_json(spec_file, spec or MINIMAL_SPEC)
    write_json(mission_file, mission or MINIMAL_MISSION)
    with patch("sys.argv", [
        "build_execution_plan",
        "--workflow-spec", str(spec_file),
        "--mission", str(mission_file),
        "--output", str(output_file),
    ]):
        main()
    return json.loads(output_file.read_text())


# ---------------------------------------------------------------------------
# Happy path
# ---------------------------------------------------------------------------

def test_happy_path_creates_execution_plan(tmp_path):
    plan = run_build(tmp_path)
    assert plan["workflow_id"] == "test-wf"


def test_execution_order_mapped_to_skills_in_order(tmp_path):
    plan = run_build(tmp_path)
    assert "skills_in_order" in plan
    assert plan["skills_in_order"] == ["exam-and-assessment-designer"]


def test_execution_order_key_not_in_output(tmp_path):
    plan = run_build(tmp_path)
    assert "execution_order" not in plan


def test_artifacts_expected_preserved(tmp_path):
    plan = run_build(tmp_path)
    assert "statement.md" in plan["artifacts_expected"]


def test_mission_title_in_plan(tmp_path):
    plan = run_build(tmp_path)
    assert plan["mission_title"] == "Test Exam"


def test_mission_title_fallback_when_missing(tmp_path):
    plan = run_build(tmp_path, mission={"level": "M1"})  # non-empty dict, but no title key
    assert plan["mission_title"] == "untitled mission"


def test_quality_gates_preserved(tmp_path):
    spec = {**MINIMAL_SPEC, "quality_gates": [{"id": "QG1", "label": "test"}]}
    plan = run_build(tmp_path, spec=spec)
    assert plan["quality_gates"] == [{"id": "QG1", "label": "test"}]


def test_empty_execution_order_produces_empty_skills(tmp_path):
    spec = {**MINIMAL_SPEC, "execution_order": []}
    plan = run_build(tmp_path, spec=spec)
    assert plan["skills_in_order"] == []


# ---------------------------------------------------------------------------
# Error cases
# ---------------------------------------------------------------------------

def test_missing_workflow_spec_exits(tmp_path):
    mission_file = tmp_path / "mission.json"
    write_json(mission_file, MINIMAL_MISSION)
    with patch("sys.argv", [
        "build_execution_plan",
        "--workflow-spec", str(tmp_path / "missing.json"),
        "--mission", str(mission_file),
        "--output", str(tmp_path / "plan.json"),
    ]):
        with pytest.raises(SystemExit):
            main()


def test_missing_mission_exits(tmp_path):
    spec_file = tmp_path / "workflow-spec.json"
    write_json(spec_file, MINIMAL_SPEC)
    with patch("sys.argv", [
        "build_execution_plan",
        "--workflow-spec", str(spec_file),
        "--mission", str(tmp_path / "missing.json"),
        "--output", str(tmp_path / "plan.json"),
    ]):
        with pytest.raises(SystemExit):
            main()


def test_missing_workflow_id_exits(tmp_path):
    spec = {k: v for k, v in MINIMAL_SPEC.items() if k != "workflow_id"}
    spec_file = tmp_path / "workflow-spec.json"
    mission_file = tmp_path / "mission.json"
    write_json(spec_file, spec)
    write_json(mission_file, MINIMAL_MISSION)
    with patch("sys.argv", [
        "build_execution_plan",
        "--workflow-spec", str(spec_file),
        "--mission", str(mission_file),
        "--output", str(tmp_path / "plan.json"),
    ]):
        with pytest.raises(SystemExit):
            main()


def test_malformed_spec_json_exits(tmp_path):
    spec_file = tmp_path / "workflow-spec.json"
    spec_file.write_text("not json", encoding="utf-8")
    mission_file = tmp_path / "mission.json"
    write_json(mission_file, MINIMAL_MISSION)
    with patch("sys.argv", [
        "build_execution_plan",
        "--workflow-spec", str(spec_file),
        "--mission", str(mission_file),
        "--output", str(tmp_path / "plan.json"),
    ]):
        with pytest.raises(SystemExit):
            main()


def test_malformed_mission_json_exits(tmp_path):
    spec_file = tmp_path / "workflow-spec.json"
    write_json(spec_file, MINIMAL_SPEC)
    mission_file = tmp_path / "mission.json"
    mission_file.write_text("not json", encoding="utf-8")
    with patch("sys.argv", [
        "build_execution_plan",
        "--workflow-spec", str(spec_file),
        "--mission", str(mission_file),
        "--output", str(tmp_path / "plan.json"),
    ]):
        with pytest.raises(SystemExit):
            main()

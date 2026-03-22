import json
import subprocess
from pathlib import Path
from unittest.mock import patch

from run_workflow import main


def write_json(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def _arg_value(cmd, flag):
    i = cmd.index(flag)
    return cmd[i + 1]


def test_run_workflow_uses_router_when_request_is_provided(tmp_path):
    example_dir = tmp_path / "example"
    workflows_root = tmp_path / "workflows"
    write_json(example_dir / "mission.json", {
        "title": "Java Exam",
        "level": "M1",
        "duration": "2h",
    })
    write_json(workflows_root / "wf-a" / "workflow-spec.json", {
        "workflow_id": "wf-a",
        "execution_order": ["pedagogical-mission-framer"],
        "required_skills": ["pedagogical-mission-framer"],
        "optional_skills": [],
        "artifacts_expected": ["mission.json"],
        "quality_gates": [],
        "human_review_required_if": [],
    })

    calls = []

    def fake_subprocess_run(cmd, check=True, timeout=None):
        calls.append(cmd)
        tool = Path(cmd[1]).name
        if tool == "route_workflow.py":
            output = Path(_arg_value(cmd, "--output"))
            write_json(output, {
                "selected_workflow": "wf-a",
                "confidence": "high",
                "human_confirmation_required": False,
            })
        elif tool == "build_execution_plan.py":
            output = Path(_arg_value(cmd, "--output"))
            write_json(output, {
                "workflow_id": "wf-a",
                "skills_in_order": ["pedagogical-mission-framer"],
                "artifacts_expected": ["mission.json"],
                "quality_gates": [],
                "human_review_required_if": [],
            })
        elif tool == "check_quality_gate.py":
            output = Path(_arg_value(cmd, "--output"))
            write_json(output, {"overall_status": "pass"})
        elif tool == "check_language_policy.py":
            output = Path(_arg_value(cmd, "--output"))
            write_json(output, {"overall_status": "pass"})
        elif tool == "finalize_run.py":
            output = Path(_arg_value(cmd, "--output"))
            write_json(output, {"status": "pass"})
        return subprocess.CompletedProcess(cmd, 0)

    with patch("subprocess.run", side_effect=fake_subprocess_run):
        with patch("sys.argv", [
            "run_workflow",
            "--request", "Create an exam",
            "--workflows-root", str(workflows_root),
            "--example", str(example_dir),
        ]):
            main()

    executed = [Path(cmd[1]).name for cmd in calls]
    assert "route_workflow.py" in executed
    assert (example_dir / "routing-decision.json").exists()
    assert (example_dir / "execution-plan.json").exists()


def test_run_workflow_passes_request_file_to_router(tmp_path):
    example_dir = tmp_path / "example"
    workflows_root = tmp_path / "workflows"
    write_json(example_dir / "mission.json", {
        "title": "Java Exam",
        "level": "M1",
        "duration": "2h",
    })
    write_json(workflows_root / "wf-a" / "workflow-spec.json", {
        "workflow_id": "wf-a",
        "execution_order": ["pedagogical-mission-framer"],
        "required_skills": ["pedagogical-mission-framer"],
        "optional_skills": [],
        "artifacts_expected": ["mission.json"],
        "quality_gates": [],
        "human_review_required_if": [],
    })

    request_file = tmp_path / "request.txt"
    request_file.write_text("Create an exam", encoding="utf-8")

    calls = []

    def fake_subprocess_run(cmd, check=True, timeout=None):
        calls.append(cmd)
        tool = Path(cmd[1]).name
        if tool == "route_workflow.py":
            output = Path(_arg_value(cmd, "--output"))
            write_json(output, {
                "selected_workflow": "wf-a",
                "confidence": "high",
                "human_confirmation_required": False,
            })
        elif tool == "build_execution_plan.py":
            output = Path(_arg_value(cmd, "--output"))
            write_json(output, {
                "workflow_id": "wf-a",
                "skills_in_order": ["pedagogical-mission-framer"],
                "artifacts_expected": ["mission.json"],
                "quality_gates": [],
                "human_review_required_if": [],
            })
        elif tool == "check_quality_gate.py":
            output = Path(_arg_value(cmd, "--output"))
            write_json(output, {"overall_status": "pass"})
        elif tool == "check_language_policy.py":
            output = Path(_arg_value(cmd, "--output"))
            write_json(output, {"overall_status": "pass"})
        elif tool == "finalize_run.py":
            output = Path(_arg_value(cmd, "--output"))
            write_json(output, {"status": "pass"})
        return subprocess.CompletedProcess(cmd, 0)

    with patch("subprocess.run", side_effect=fake_subprocess_run):
        with patch("sys.argv", [
            "run_workflow",
            "--request-file", str(request_file),
            "--workflows-root", str(workflows_root),
            "--example", str(example_dir),
        ]):
            main()

    router_cmd = next(cmd for cmd in calls if Path(cmd[1]).name == "route_workflow.py")
    assert "--request-file" in router_cmd
    assert str(request_file) in router_cmd
    assert "--request" not in router_cmd


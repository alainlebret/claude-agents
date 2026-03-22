import json
import subprocess
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

from check_quality_gate import eval_typed_gate, check_artifacts, main


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def write_json(path: Path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def gate(type_, **params):
    return {"type": type_, "params": params}


def make_plan(tmp_path, gates=None, artifacts=None):
    plan = {
        "workflow_id": "test-wf",
        "artifacts_expected": artifacts or [],
        "quality_gates": gates or [],
    }
    plan_file = tmp_path / "execution-plan.json"
    write_json(plan_file, plan)
    return plan_file


def run_main(tmp_path, plan_file):
    output = tmp_path / "quality-report.json"
    with patch("sys.argv", [
        "check_quality_gate",
        "--example", str(tmp_path),
        "--execution-plan", str(plan_file),
        "--output", str(output),
    ]):
        try:
            main()
        except SystemExit as exc:
            if exc.code not in (0, 1, None):
                raise
    return json.loads(output.read_text())


# ---------------------------------------------------------------------------
# artifact_exists gate
# ---------------------------------------------------------------------------

def test_artifact_exists_pass(tmp_path):
    (tmp_path / "statement.md").write_text("content")
    status, _ = eval_typed_gate(tmp_path, gate("artifact_exists", path="statement.md"))
    assert status == "pass"


def test_artifact_exists_fail_missing(tmp_path):
    status, note = eval_typed_gate(tmp_path, gate("artifact_exists", path="statement.md"))
    assert status == "fail"
    assert "missing" in note


def test_artifact_exists_path_traversal_rejected(tmp_path):
    status, note = eval_typed_gate(tmp_path, gate("artifact_exists", path="../../etc/passwd"))
    assert status == "fail"
    assert "traversal" in note


def test_artifact_exists_missing_path_param(tmp_path):
    status, _ = eval_typed_gate(tmp_path, {"type": "artifact_exists", "params": {}})
    assert status == "review"


def test_artifact_exists_nested_path(tmp_path):
    (tmp_path / "ref").mkdir()
    (tmp_path / "ref" / "source.c").write_text("int main(){}")
    status, _ = eval_typed_gate(tmp_path, gate("artifact_exists", path="ref/source.c"))
    assert status == "pass"


# ---------------------------------------------------------------------------
# directory_nonempty gate
# ---------------------------------------------------------------------------

def test_directory_nonempty_pass(tmp_path):
    d = tmp_path / "subdir"
    d.mkdir()
    (d / "file.c").write_text("code")
    status, _ = eval_typed_gate(tmp_path, gate("directory_nonempty", path="subdir"))
    assert status == "pass"


def test_directory_empty_fails(tmp_path):
    (tmp_path / "empty").mkdir()
    status, note = eval_typed_gate(tmp_path, gate("directory_nonempty", path="empty"))
    assert status == "fail"
    assert "empty" in note


def test_directory_missing_fails(tmp_path):
    status, note = eval_typed_gate(tmp_path, gate("directory_nonempty", path="missing"))
    assert status == "fail"
    assert "missing" in note


def test_directory_is_a_file_fails(tmp_path):
    (tmp_path / "notadir").write_text("text")
    status, note = eval_typed_gate(tmp_path, gate("directory_nonempty", path="notadir"))
    assert status == "fail"
    assert "not a directory" in note


# ---------------------------------------------------------------------------
# json_field_equals gate
# ---------------------------------------------------------------------------

def test_json_field_equals_pass(tmp_path):
    write_json(tmp_path / "report.json", {"status": "pass"})
    status, _ = eval_typed_gate(tmp_path, gate("json_field_equals", path="report.json", field="status", expected="pass"))
    assert status == "pass"


def test_json_field_equals_wrong_value_fails(tmp_path):
    write_json(tmp_path / "report.json", {"status": "fail"})
    status, note = eval_typed_gate(tmp_path, gate("json_field_equals", path="report.json", field="status", expected="pass"))
    assert status == "fail"
    assert "fail" in note


def test_json_field_equals_missing_file_fails(tmp_path):
    status, _ = eval_typed_gate(tmp_path, gate("json_field_equals", path="missing.json", field="status", expected="pass"))
    assert status == "fail"


def test_json_field_equals_invalid_json_fails(tmp_path):
    (tmp_path / "bad.json").write_text("not json")
    status, _ = eval_typed_gate(tmp_path, gate("json_field_equals", path="bad.json", field="status", expected="pass"))
    assert status == "fail"


def test_json_field_equals_missing_field_fails(tmp_path):
    write_json(tmp_path / "report.json", {"other": "value"})
    status, _ = eval_typed_gate(tmp_path, gate("json_field_equals", path="report.json", field="status", expected="pass"))
    assert status == "fail"


def test_json_field_equals_nested_dotpath(tmp_path):
    write_json(tmp_path / "data.json", {"a": {"b": "ok"}})
    status, _ = eval_typed_gate(tmp_path, gate("json_field_equals", path="data.json", field="a.b", expected="ok"))
    assert status == "pass"


# ---------------------------------------------------------------------------
# threshold_max gate
# ---------------------------------------------------------------------------

def test_threshold_max_within_limit_pass(tmp_path):
    write_json(tmp_path / "metrics.json", {"score": 85})
    status, _ = eval_typed_gate(tmp_path, gate("threshold_max", path="metrics.json", field="score", max=100))
    assert status == "pass"


def test_threshold_max_at_limit_pass(tmp_path):
    write_json(tmp_path / "metrics.json", {"score": 100})
    status, _ = eval_typed_gate(tmp_path, gate("threshold_max", path="metrics.json", field="score", max=100))
    assert status == "pass"


def test_threshold_max_exceeds_limit_fails(tmp_path):
    write_json(tmp_path / "metrics.json", {"score": 101})
    status, note = eval_typed_gate(tmp_path, gate("threshold_max", path="metrics.json", field="score", max=100))
    assert status == "fail"
    assert "101" in note


def test_threshold_max_non_numeric_field_fails(tmp_path):
    write_json(tmp_path / "metrics.json", {"score": "high"})
    status, _ = eval_typed_gate(tmp_path, gate("threshold_max", path="metrics.json", field="score", max=100))
    assert status == "fail"


def test_threshold_max_float_values(tmp_path):
    write_json(tmp_path / "metrics.json", {"ratio": 0.95})
    status, _ = eval_typed_gate(tmp_path, gate("threshold_max", path="metrics.json", field="ratio", max=1.0))
    assert status == "pass"


# ---------------------------------------------------------------------------
# manual_attestation gate
# ---------------------------------------------------------------------------

def test_manual_attestation_is_review(tmp_path):
    status, note = eval_typed_gate(tmp_path, {"type": "manual_attestation", "params": {}})
    assert status == "review"
    assert "attestation" in note.lower()


# ---------------------------------------------------------------------------
# Unknown gate type
# ---------------------------------------------------------------------------

def test_unknown_gate_type_is_review(tmp_path):
    status, _ = eval_typed_gate(tmp_path, {"type": "nonexistent_gate", "params": {}})
    assert status == "review"


# ---------------------------------------------------------------------------
# check_artifacts
# ---------------------------------------------------------------------------

def test_check_artifacts_all_present(tmp_path):
    (tmp_path / "statement.md").write_text("content")
    (tmp_path / "rubric.md").write_text("content")
    ok, _ = check_artifacts(tmp_path, ["statement.md", "rubric.md"])
    assert ok


def test_check_artifacts_missing_file(tmp_path):
    (tmp_path / "statement.md").write_text("content")
    ok, note = check_artifacts(tmp_path, ["statement.md", "rubric.md"])
    assert not ok
    assert "rubric.md" in note


def test_check_artifacts_post_check_files_skipped(tmp_path):
    # quality-report.json and run-manifest.json are always skipped
    ok, _ = check_artifacts(tmp_path, ["quality-report.json", "run-manifest.json"])
    assert ok


def test_check_artifacts_path_traversal_rejected(tmp_path):
    ok, note = check_artifacts(tmp_path, ["../../etc/passwd"])
    assert not ok


# ---------------------------------------------------------------------------
# overall_status via main()
# ---------------------------------------------------------------------------

def test_overall_status_pass_all_gates_pass(tmp_path):
    (tmp_path / "statement.md").write_text("content")
    plan_file = make_plan(tmp_path, gates=[
        {"id": "QG1", "type": "artifact_exists", "severity": "required",
         "params": {"path": "statement.md"}},
    ])
    report = run_main(tmp_path, plan_file)
    assert report["overall_status"] == "pass"


def test_overall_status_fail_required_gate_fails(tmp_path):
    plan_file = make_plan(tmp_path, gates=[
        {"id": "QG1", "type": "artifact_exists", "severity": "required",
         "params": {"path": "missing.md"}},
    ])
    report = run_main(tmp_path, plan_file)
    assert report["overall_status"] == "fail"


def test_overall_status_review_manual_attestation(tmp_path):
    plan_file = make_plan(tmp_path, gates=[
        {"id": "QG1", "type": "manual_attestation", "severity": "required", "params": {}},
    ])
    report = run_main(tmp_path, plan_file)
    assert report["overall_status"] == "review"


def test_warning_gate_fail_does_not_make_overall_fail(tmp_path):
    plan_file = make_plan(tmp_path, gates=[
        {"id": "QG1", "type": "artifact_exists", "severity": "warning",
         "params": {"path": "optional.md"}},
    ])
    report = run_main(tmp_path, plan_file)
    # PC-ARTIFACTS passes (empty artifacts_expected), warning gate fails → overall is not "fail"
    assert report["overall_status"] != "fail"


def test_report_written_even_on_fail(tmp_path):
    plan_file = make_plan(tmp_path, gates=[
        {"id": "QG1", "type": "artifact_exists", "severity": "required",
         "params": {"path": "missing.md"}},
    ])
    run_main(tmp_path, plan_file)
    assert (tmp_path / "quality-report.json").exists()


# ---------------------------------------------------------------------------
# command_exit_zero gate
# ---------------------------------------------------------------------------

def _cmd_gate(cmd, cwd=".", timeout_sec=10):
    return {"type": "command_exit_zero", "params": {"cmd": cmd, "cwd": cwd, "timeout_sec": timeout_sec}}


def test_command_exit_zero_pass(tmp_path):
    mock_result = MagicMock()
    mock_result.returncode = 0
    with patch("check_quality_gate.subprocess.run", return_value=mock_result):
        status, note = eval_typed_gate(tmp_path, _cmd_gate(["javac", "-d", ".", "Main.java"]))
    assert status == "pass"


def test_command_exit_zero_nonzero_returncode_fails(tmp_path):
    mock_result = MagicMock()
    mock_result.returncode = 1
    with patch("check_quality_gate.subprocess.run", return_value=mock_result):
        status, note = eval_typed_gate(tmp_path, _cmd_gate(["javac", "-d", ".", "Main.java"]))
    assert status == "fail"
    assert "failed" in note.lower()


def test_command_exit_zero_policy_rejects_disallowed_binary(tmp_path):
    status, note = eval_typed_gate(tmp_path, _cmd_gate(["rm", "-rf", "."]))
    assert status == "fail"
    assert "policy" in note.lower()


def test_command_exit_zero_policy_rejects_path_executable(tmp_path):
    status, note = eval_typed_gate(tmp_path, _cmd_gate(["./run.sh"]))
    assert status == "fail"
    assert "policy" in note.lower()


def test_command_exit_zero_timeout_fails(tmp_path):
    with patch(
        "check_quality_gate.subprocess.run",
        side_effect=subprocess.TimeoutExpired(cmd=["javac", "-d", ".", "x.java"], timeout=1),
    ):
        status, note = eval_typed_gate(tmp_path, _cmd_gate(["javac", "-d", ".", "x.java"], timeout_sec=1))
    assert status == "fail"
    assert "timed out" in note.lower()


def test_command_exit_zero_missing_cwd_fails(tmp_path):
    status, note = eval_typed_gate(tmp_path, _cmd_gate(["cargo", "build"], cwd="nonexistent/"))
    assert status == "fail"
    assert "missing" in note.lower()


def test_command_exit_zero_exceeds_max_timeout_fails(tmp_path):
    status, note = eval_typed_gate(tmp_path, _cmd_gate(["cargo", "build"], timeout_sec=9999))
    assert status == "fail"
    assert "timeout" in note.lower()


def test_command_exit_zero_empty_cmd_is_review(tmp_path):
    status, _ = eval_typed_gate(tmp_path, _cmd_gate([]))
    assert status == "review"


def test_command_exit_zero_cargo_build_allowed(tmp_path):
    mock_result = MagicMock()
    mock_result.returncode = 0
    with patch("check_quality_gate.subprocess.run", return_value=mock_result):
        status, _ = eval_typed_gate(tmp_path, _cmd_gate(["cargo", "build"]))
    assert status == "pass"


def test_command_exit_zero_cmake_build_allowed(tmp_path):
    mock_result = MagicMock()
    mock_result.returncode = 0
    with patch("check_quality_gate.subprocess.run", return_value=mock_result):
        status, _ = eval_typed_gate(tmp_path, _cmd_gate(["cmake", "--build", "build/"]))
    assert status == "pass"

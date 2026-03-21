import json
import pytest
from pathlib import Path
from unittest.mock import patch

from finalize_run import main


def write_json(path: Path, data: dict):
    path.write_text(json.dumps(data), encoding="utf-8")


MINIMAL_SPEC = {
    "workflow_id": "test-wf",
    "execution_order": [],
    "input_contract": ["mission.json"],
    "artifacts_expected": ["statement.md", "rubric.md"],
}

MINIMAL_PLAN = {
    "workflow_id": "test-wf",
    "skills_in_order": [],
    "artifacts_expected": ["statement.md", "rubric.md"],
    "quality_gates": [],
}


def run_finalize(tmp_path, quality_report_path=None):
    spec_file = tmp_path / "workflow-spec.json"
    plan_file = tmp_path / "execution-plan.json"
    output_file = tmp_path / "run-manifest.json"
    write_json(spec_file, MINIMAL_SPEC)
    write_json(plan_file, MINIMAL_PLAN)

    args = [
        "finalize_run",
        "--workflow-spec", str(spec_file),
        "--execution-plan", str(plan_file),
        "--example", str(tmp_path),
        "--output", str(output_file),
    ]
    if quality_report_path:
        args += ["--quality-report", str(quality_report_path)]

    with patch("sys.argv", args):
        main()

    return json.loads(output_file.read_text())


# ---------------------------------------------------------------------------
# Status logic
# ---------------------------------------------------------------------------

def test_all_artifacts_present_is_pass(tmp_path):
    (tmp_path / "statement.md").write_text("content")
    (tmp_path / "rubric.md").write_text("content")
    manifest = run_finalize(tmp_path)
    assert manifest["status"] == "pass"


def test_missing_artifact_is_review(tmp_path):
    (tmp_path / "statement.md").write_text("content")
    # rubric.md absent
    manifest = run_finalize(tmp_path)
    assert manifest["status"] == "review"


def test_quality_report_overrides_status_to_fail(tmp_path):
    (tmp_path / "statement.md").write_text("content")
    (tmp_path / "rubric.md").write_text("content")
    qr = tmp_path / "quality-report.json"
    write_json(qr, {"overall_status": "fail"})
    manifest = run_finalize(tmp_path, quality_report_path=qr)
    assert manifest["status"] == "fail"


def test_quality_report_overrides_status_to_review(tmp_path):
    (tmp_path / "statement.md").write_text("content")
    (tmp_path / "rubric.md").write_text("content")
    qr = tmp_path / "quality-report.json"
    write_json(qr, {"overall_status": "review"})
    manifest = run_finalize(tmp_path, quality_report_path=qr)
    assert manifest["status"] == "review"


def test_invalid_quality_report_json_falls_back(tmp_path, capsys):
    (tmp_path / "statement.md").write_text("content")
    (tmp_path / "rubric.md").write_text("content")
    qr = tmp_path / "quality-report.json"
    qr.write_text("not valid json", encoding="utf-8")
    manifest = run_finalize(tmp_path, quality_report_path=qr)
    # Falls back to artifact-presence check → all present → pass
    assert manifest["status"] == "pass"
    captured = capsys.readouterr()
    assert "invalid JSON" in captured.err


def test_quality_report_unknown_status_not_applied(tmp_path):
    (tmp_path / "statement.md").write_text("content")
    (tmp_path / "rubric.md").write_text("content")
    qr = tmp_path / "quality-report.json"
    write_json(qr, {"overall_status": "running"})  # not a valid completed status
    manifest = run_finalize(tmp_path, quality_report_path=qr)
    # "running" not in {pass, review, fail} → fallback to artifact check → pass
    assert manifest["status"] == "pass"


# ---------------------------------------------------------------------------
# Manifest structure
# ---------------------------------------------------------------------------

def test_manifest_has_required_fields(tmp_path):
    manifest = run_finalize(tmp_path)
    for field in ("run_id", "workflow_id", "status", "completed_at",
                  "skills_used", "artifacts_in", "artifacts_out", "quality_gates"):
        assert field in manifest, f"Missing field: {field}"


def test_run_id_starts_with_workflow_id(tmp_path):
    manifest = run_finalize(tmp_path)
    assert manifest["run_id"].startswith("RUN-TEST-WF-")


def test_artifacts_out_lists_present_files(tmp_path):
    (tmp_path / "statement.md").write_text("content")
    manifest = run_finalize(tmp_path)
    assert "statement.md" in manifest["artifacts_out"]
    assert "rubric.md" not in manifest["artifacts_out"]


def test_workflow_id_in_manifest(tmp_path):
    manifest = run_finalize(tmp_path)
    assert manifest["workflow_id"] == "test-wf"


# ---------------------------------------------------------------------------
# Error cases
# ---------------------------------------------------------------------------

def test_missing_workflow_spec_exits(tmp_path):
    plan_file = tmp_path / "execution-plan.json"
    write_json(plan_file, MINIMAL_PLAN)
    with patch("sys.argv", [
        "finalize_run",
        "--workflow-spec", str(tmp_path / "missing.json"),
        "--execution-plan", str(plan_file),
        "--example", str(tmp_path),
        "--output", str(tmp_path / "run-manifest.json"),
    ]):
        with pytest.raises(SystemExit):
            main()


def test_missing_execution_plan_exits(tmp_path):
    spec_file = tmp_path / "workflow-spec.json"
    write_json(spec_file, MINIMAL_SPEC)
    with patch("sys.argv", [
        "finalize_run",
        "--workflow-spec", str(spec_file),
        "--execution-plan", str(tmp_path / "missing.json"),
        "--example", str(tmp_path),
        "--output", str(tmp_path / "run-manifest.json"),
    ]):
        with pytest.raises(SystemExit):
            main()

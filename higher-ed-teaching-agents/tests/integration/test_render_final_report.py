import json
import pytest
from pathlib import Path
from unittest.mock import patch

from render_final_report import main


def write_json(path: Path, data: dict):
    path.write_text(json.dumps(data), encoding="utf-8")


def setup_run_dir(tmp_path, *, status="pass", artifacts_out=None,
                  artifacts_expected=None, with_language_report=False):
    artifacts_expected = artifacts_expected or ["statement.md", "rubric.md"]
    artifacts_out = artifacts_out if artifacts_out is not None else list(artifacts_expected)

    write_json(tmp_path / "run-manifest.json", {
        "run_id": "RUN-TEST-WF-20260101T120000Z",
        "workflow_id": "test-wf",
        "status": status,
        "skills_used": ["exam-and-assessment-designer"],
        "artifacts_in": ["mission.json"],
        "artifacts_out": artifacts_out,
        "quality_gates": [],
        "created_at": "2026-01-01T10:00:00Z",
        "completed_at": "2026-01-01T12:00:00Z",
    })
    write_json(tmp_path / "execution-plan.json", {
        "workflow_id": "test-wf",
        "mission_file": "mission.json",
        "skills_in_order": ["exam-and-assessment-designer"],
        "artifacts_expected": artifacts_expected,
        "quality_gates": [],
    })
    write_json(tmp_path / "quality-report.json", {
        "artifact": "test-example",
        "workflow_id": "test-wf",
        "programmatic_checks": [{"id": "PC-1", "status": status, "note": "checked"}],
        "rubric_checks": [],
        "llm_audit_checks": [],
        "overall_status": status,
    })

    if with_language_report:
        write_json(tmp_path / "language-report.json", {
            "example": "test",
            "checks": [{"artifact": "statement.md", "expected_language": "fr",
                        "detected_language": "fr", "status": status}],
            "overall_status": status,
        })


def run_render(tmp_path):
    with patch("sys.argv", ["render_final_report", "--run-dir", str(tmp_path)]):
        main()
    return (tmp_path / "final-report.md").read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Basic output
# ---------------------------------------------------------------------------

def test_creates_final_report_md(tmp_path):
    setup_run_dir(tmp_path)
    run_render(tmp_path)
    assert (tmp_path / "final-report.md").exists()


def test_report_contains_run_id(tmp_path):
    setup_run_dir(tmp_path)
    report = run_render(tmp_path)
    assert "RUN-TEST-WF-20260101T120000Z" in report


def test_report_contains_workflow_id(tmp_path):
    setup_run_dir(tmp_path)
    report = run_render(tmp_path)
    assert "test-wf" in report


def test_report_lists_skill(tmp_path):
    setup_run_dir(tmp_path)
    report = run_render(tmp_path)
    assert "exam-and-assessment-designer" in report


# ---------------------------------------------------------------------------
# Artifact presence markers
# ---------------------------------------------------------------------------

def test_all_artifacts_marked_present(tmp_path):
    setup_run_dir(tmp_path,
                  artifacts_expected=["statement.md", "rubric.md"],
                  artifacts_out=["statement.md", "rubric.md"])
    report = run_render(tmp_path)
    assert "statement.md" in report
    assert "rubric.md" in report
    assert report.count("present") >= 2


def test_missing_artifact_marked_missing(tmp_path):
    setup_run_dir(tmp_path,
                  artifacts_expected=["statement.md", "rubric.md"],
                  artifacts_out=["statement.md"])  # rubric.md missing
    report = run_render(tmp_path)
    assert "missing" in report


# ---------------------------------------------------------------------------
# Conclusion logic
# ---------------------------------------------------------------------------

def test_pass_status_conclusion_says_passed(tmp_path):
    setup_run_dir(tmp_path, status="pass")
    report = run_render(tmp_path)
    assert "passed" in report.lower()


def test_review_status_conclusion_says_review(tmp_path):
    setup_run_dir(tmp_path, status="review")
    report = run_render(tmp_path)
    assert "review" in report.lower()


def test_fail_status_conclusion_says_review(tmp_path):
    setup_run_dir(tmp_path, status="fail")
    report = run_render(tmp_path)
    # Fail → "requires review" conclusion
    assert "review" in report.lower()


# ---------------------------------------------------------------------------
# Language report section
# ---------------------------------------------------------------------------

def test_language_section_present_when_report_exists(tmp_path):
    setup_run_dir(tmp_path, with_language_report=True)
    report = run_render(tmp_path)
    assert "Language checks" in report


def test_language_section_absent_when_no_language_report(tmp_path):
    setup_run_dir(tmp_path, with_language_report=False)
    report = run_render(tmp_path)
    assert "Language checks" not in report


def test_language_report_not_required_no_crash(tmp_path):
    setup_run_dir(tmp_path, with_language_report=False)
    run_render(tmp_path)  # should not raise
    assert (tmp_path / "final-report.md").exists()


# ---------------------------------------------------------------------------
# Error cases
# ---------------------------------------------------------------------------

def test_missing_run_manifest_exits(tmp_path):
    with patch("sys.argv", ["render_final_report", "--run-dir", str(tmp_path)]):
        with pytest.raises(SystemExit):
            main()


def test_missing_quality_report_exits(tmp_path):
    write_json(tmp_path / "run-manifest.json", {
        "run_id": "RUN-TEST-20260101T120000Z", "workflow_id": "test-wf", "status": "pass",
    })
    write_json(tmp_path / "execution-plan.json", {
        "workflow_id": "test-wf", "mission_file": "mission.json",
        "skills_in_order": [], "artifacts_expected": [],
    })
    # quality-report.json deliberately missing
    with patch("sys.argv", ["render_final_report", "--run-dir", str(tmp_path)]):
        with pytest.raises(SystemExit):
            main()


def test_run_dir_not_found_exits(tmp_path):
    with patch("sys.argv", ["render_final_report", "--run-dir", str(tmp_path / "nonexistent")]):
        with pytest.raises(SystemExit):
            main()

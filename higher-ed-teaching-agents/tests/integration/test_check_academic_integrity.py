import json
from pathlib import Path
from unittest.mock import patch

from check_academic_integrity import main


def run_check(tmp_path: Path, review_threshold: float = 0.72):
    out = tmp_path / "integrity-report.json"
    with patch("sys.argv", [
        "check_academic_integrity",
        "--submissions-dir", str(tmp_path / "submissions"),
        "--output", str(out),
        "--review-threshold", str(review_threshold),
    ]):
        main()
    return json.loads(out.read_text(encoding="utf-8")), out


def test_insufficient_submissions_returns_review(tmp_path):
    s1 = tmp_path / "submissions" / "student-01"
    s1.mkdir(parents=True)
    (s1 / "main.py").write_text("print('hello')\n", encoding="utf-8")

    report, out = run_check(tmp_path)
    assert out.exists()
    assert report["overall_status"] == "review"
    assert report["pair_findings"] == []


def test_identical_submissions_flag_pair_and_emit_cases(tmp_path):
    s1 = tmp_path / "submissions" / "student-01"
    s2 = tmp_path / "submissions" / "student-02"
    s3 = tmp_path / "submissions" / "student-03"
    for p in (s1, s2, s3):
        p.mkdir(parents=True)

    same_code = "def solve(x):\n    if x > 0:\n        return x + 1\n    return 0\n"
    (s1 / "main.py").write_text(same_code, encoding="utf-8")
    (s2 / "main.py").write_text(same_code, encoding="utf-8")
    (s3 / "main.py").write_text("def solve(x):\n    return x * 2\n", encoding="utf-8")

    report, out = run_check(tmp_path, review_threshold=0.50)
    assert out.exists()
    assert report["overall_status"] in {"review", "fail"}
    assert len(report["pair_findings"]) >= 1

    summary_csv = tmp_path / "integrity-summary.csv"
    cases_dir = tmp_path / "integrity-cases"
    assert summary_csv.exists()
    assert cases_dir.exists()


def test_two_distinct_clusters_flagged_independently(tmp_path):
    # Group A: s1/s2 share identical code; Group B: s3/s4 share different identical code.
    # With fail_threshold=0.50, both pairs are severe → overall_status must be "fail".
    group_a = "def solve(x):\n    if x > 0:\n        return x + 1\n    else:\n        return 0\n"
    group_b = "def compute(n):\n    while n > 0:\n        n = n - 1\n    return n\n"

    for name, code in [("s1", group_a), ("s2", group_a), ("s3", group_b), ("s4", group_b)]:
        d = tmp_path / "submissions" / name
        d.mkdir(parents=True)
        (d / "main.py").write_text(code, encoding="utf-8")

    out = tmp_path / "integrity-report.json"
    with patch("sys.argv", [
        "check_academic_integrity",
        "--submissions-dir", str(tmp_path / "submissions"),
        "--output", str(out),
        "--review-threshold", "0.50",
        "--fail-threshold", "0.50",
    ]):
        main()

    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["overall_status"] == "fail"
    assert len(report["clusters"]) == 2
    for cluster in report["clusters"]:
        assert len(cluster["members"]) == 2


def test_diverse_submissions_pass(tmp_path):
    # Three structurally distinct programs → combined similarity below default threshold.
    submissions = {
        "s1": "result = 1 + 2 + 3 + 4 + 5\n",
        "s2": "output = True\n",
        "s3": "def foo(n):\n    return n\n",
    }
    for name, code in submissions.items():
        d = tmp_path / "submissions" / name
        d.mkdir(parents=True)
        (d / "main.py").write_text(code, encoding="utf-8")

    out = tmp_path / "integrity-report.json"
    with patch("sys.argv", [
        "check_academic_integrity",
        "--submissions-dir", str(tmp_path / "submissions"),
        "--output", str(out),
    ]):
        main()

    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["overall_status"] == "pass"
    assert report["pair_findings"] == []
    assert report["clusters"] == []


def test_csv_output_has_correct_columns(tmp_path):
    same_code = "def solve(x):\n    if x > 0:\n        return x + 1\n    return 0\n"
    for name in ("s1", "s2"):
        d = tmp_path / "submissions" / name
        d.mkdir(parents=True)
        (d / "main.py").write_text(same_code, encoding="utf-8")

    out = tmp_path / "integrity-report.json"
    csv_out = tmp_path / "summary.csv"
    with patch("sys.argv", [
        "check_academic_integrity",
        "--submissions-dir", str(tmp_path / "submissions"),
        "--output", str(out),
        "--summary-csv", str(csv_out),
        "--review-threshold", "0.50",
    ]):
        main()

    import csv
    rows = list(csv.DictReader(csv_out.open(encoding="utf-8")))
    assert rows, "CSV must not be empty"
    assert set(rows[0].keys()) == {"student_id", "risk_score", "flagged"}
    student_ids = {r["student_id"] for r in rows}
    assert "s1" in student_ids and "s2" in student_ids


def test_custom_cases_dir(tmp_path):
    same_code = "def solve(x):\n    if x > 0:\n        return x + 1\n    return 0\n"
    for name in ("s1", "s2"):
        d = tmp_path / "submissions" / name
        d.mkdir(parents=True)
        (d / "main.py").write_text(same_code, encoding="utf-8")

    out = tmp_path / "integrity-report.json"
    cases = tmp_path / "my-cases"
    with patch("sys.argv", [
        "check_academic_integrity",
        "--submissions-dir", str(tmp_path / "submissions"),
        "--output", str(out),
        "--cases-dir", str(cases),
        "--review-threshold", "0.50",
    ]):
        main()

    assert cases.exists()
    assert any(cases.iterdir()), "cases dir must contain at least one case file"


def test_evidence_dir_flag_accepted(tmp_path):
    # --evidence-dir is an accepted alias for --submissions-dir.
    code = "x = 1\n"
    for name in ("s1", "s2"):
        d = tmp_path / "evidence" / name
        d.mkdir(parents=True)
        (d / "main.py").write_text(code, encoding="utf-8")

    out = tmp_path / "integrity-report.json"
    with patch("sys.argv", [
        "check_academic_integrity",
        "--evidence-dir", str(tmp_path / "evidence"),
        "--output", str(out),
    ]):
        main()

    assert out.exists()
    report = json.loads(out.read_text(encoding="utf-8"))
    assert "overall_status" in report


def test_missing_source_dir_exits(tmp_path):
    out = tmp_path / "integrity-report.json"
    with patch("sys.argv", [
        "check_academic_integrity",
        "--submissions-dir", str(tmp_path / "nonexistent"),
        "--output", str(out),
    ]):
        try:
            main()
            assert False, "Expected SystemExit"
        except SystemExit:
            pass


def test_fail_threshold_controls_severity(tmp_path):
    same_code = "def solve(x):\n    if x > 0:\n        return x + 1\n    return 0\n"
    for name in ("s1", "s2"):
        d = tmp_path / "submissions" / name
        d.mkdir(parents=True)
        (d / "main.py").write_text(same_code, encoding="utf-8")

    out = tmp_path / "integrity-report.json"
    # Set fail_threshold very high → pair should be "review", not "fail"
    with patch("sys.argv", [
        "check_academic_integrity",
        "--submissions-dir", str(tmp_path / "submissions"),
        "--output", str(out),
        "--review-threshold", "0.50",
        "--fail-threshold", "0.999",
    ]):
        main()

    report = json.loads(out.read_text(encoding="utf-8"))
    assert len(report["pair_findings"]) >= 1
    for finding in report["pair_findings"]:
        assert finding["severity"] == "review"

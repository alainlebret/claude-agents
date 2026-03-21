from pathlib import Path
from check_language_policy import add_check


# ---------------------------------------------------------------------------
# Missing file
# ---------------------------------------------------------------------------

def test_missing_file_status_review(tmp_path):
    checks = []
    add_check(checks, tmp_path / "statement.md", "fr")
    assert checks[0]["status"] == "review"
    assert checks[0]["detected_language"] == "missing"


# ---------------------------------------------------------------------------
# JSON files always pass
# ---------------------------------------------------------------------------

def test_json_file_always_passes_regardless_of_expected_language(tmp_path):
    f = tmp_path / "report.json"
    f.write_text('{"key": "value"}', encoding="utf-8")
    checks = []
    add_check(checks, f, "fr")
    assert checks[0]["status"] == "pass"
    assert checks[0]["detected_language"] == "n/a"


# ---------------------------------------------------------------------------
# French content
# ---------------------------------------------------------------------------

def test_french_file_as_fr_passes(tmp_path):
    text = (
        "L'étudiant doit livrer un barème de correction. "
        "Le critère de clarté est essentiel. "
        "L'énoncé doit être précis et complet."
    )
    f = tmp_path / "statement.md"
    f.write_text(text, encoding="utf-8")
    checks = []
    add_check(checks, f, "fr")
    assert checks[0]["status"] == "pass"


def test_french_file_with_english_terminology_fails(tmp_path):
    text = (
        "L'étudiant doit livrer un rubric de correction. "
        "Le barème contient un rubric principal."
    )
    f = tmp_path / "statement.md"
    f.write_text(text, encoding="utf-8")
    checks = []
    add_check(checks, f, "fr")
    assert checks[0]["status"] == "fail"
    assert "violation" in checks[0]["note"].lower()


def test_french_file_with_learning_outcomes_violation_fails(tmp_path):
    text = (
        "Les learning outcomes sont listés dans ce barème. "
        "L'étudiant doit remplir les critères suivants."
    )
    f = tmp_path / "statement.md"
    f.write_text(text, encoding="utf-8")
    checks = []
    add_check(checks, f, "fr")
    assert checks[0]["status"] == "fail"


# ---------------------------------------------------------------------------
# English content
# ---------------------------------------------------------------------------

def test_english_file_as_en_passes(tmp_path):
    text = (
        "The student must submit the assignment on time. "
        "The instructor will grade the rubric submission. "
        "The expected deliverable must be complete."
    )
    f = tmp_path / "statement.en.md"
    f.write_text(text, encoding="utf-8")
    checks = []
    add_check(checks, f, "en")
    assert checks[0]["status"] == "pass"


def test_english_file_where_french_expected_is_review(tmp_path):
    text = (
        "The student must submit the assignment on time. "
        "The instructor will grade the submission and provide feedback."
    )
    f = tmp_path / "statement.md"
    f.write_text(text, encoding="utf-8")
    checks = []
    add_check(checks, f, "fr")
    assert checks[0]["status"] == "review"


# ---------------------------------------------------------------------------
# Filename convention fallback
# ---------------------------------------------------------------------------

def test_en_md_filename_with_inconclusive_heuristic_passes(tmp_path):
    # Pure code — heuristic returns "unknown"; filename suffix declares "en"
    text = "int main(void) { fork(); pipe(fd); dup2(fd[0], 0); return 0; }"
    f = tmp_path / "reference.en.md"
    f.write_text(text, encoding="utf-8")
    checks = []
    add_check(checks, f, "en")
    assert checks[0]["status"] == "pass"
    assert checks[0]["detected_language"] == "unknown"


def test_fr_md_filename_with_inconclusive_heuristic_passes(tmp_path):
    text = "int main(void) { fork(); pipe(fd); return 0; }"
    f = tmp_path / "reference.fr.md"
    f.write_text(text, encoding="utf-8")
    checks = []
    add_check(checks, f, "fr")
    assert checks[0]["status"] == "pass"


# ---------------------------------------------------------------------------
# Artifact metadata
# ---------------------------------------------------------------------------

def test_check_records_artifact_name(tmp_path):
    f = tmp_path / "rubric.md"
    f.write_text("content", encoding="utf-8")
    checks = []
    add_check(checks, f, "fr")
    assert checks[0]["artifact"] == "rubric.md"


def test_check_records_expected_language(tmp_path):
    f = tmp_path / "statement.md"
    f.write_text("content", encoding="utf-8")
    checks = []
    add_check(checks, f, "fr")
    assert checks[0]["expected_language"] == "fr"

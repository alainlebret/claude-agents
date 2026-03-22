import json
from pathlib import Path

from route_workflow import (
    tokenize,
    score_workflow,
    confidence_from_scores,
    trigger_applies,
    evaluate_skip_conditions,
)


# ---------------------------------------------------------------------------
# tokenize
# ---------------------------------------------------------------------------

def test_tokenize_removes_stopwords():
    tokens = tokenize("create an exam")
    assert "create" in tokens
    assert "an" not in tokens


def test_tokenize_lowercases_input():
    tokens = tokenize("Java EXAM Machine")
    assert "java" in tokens
    assert "exam" in tokens
    assert "machine" in tokens


def test_tokenize_removes_french_stopwords():
    tokens = tokenize("créer un examen de niveau M1")
    assert "un" not in tokens
    assert "de" not in tokens


def test_tokenize_handles_empty_string():
    assert tokenize("") == set()


def test_tokenize_strips_stopwords_only():
    tokens = tokenize("the")
    assert tokens == set()


# ---------------------------------------------------------------------------
# score_workflow
# ---------------------------------------------------------------------------

def _bare_spec():
    return {"description": "", "artifacts_expected": []}


def test_score_workflow_token_overlap_increases_score():
    spec = {"description": "exam workflow", "artifacts_expected": []}
    score, reasons = score_workflow("create-exam", spec, "create an exam", tokenize("create an exam"))
    assert score > 0
    assert any("token-overlap" in r for r in reasons)


def test_score_workflow_exact_id_in_request_gives_bonus():
    spec = _bare_spec()
    score, reasons = score_workflow("create-exam", spec, "create-exam workflow", tokenize("create-exam workflow"))
    assert any("exact-workflow-id" in r for r in reasons)
    assert score >= 30


def test_score_workflow_keyword_match_for_java():
    spec = _bare_spec()
    _, reasons = score_workflow("java-exam-end-to-end", spec, "build a java exam", tokenize("build a java exam"))
    assert any("keyword:java" in r for r in reasons)


def test_score_workflow_keyword_match_for_rust():
    spec = _bare_spec()
    _, reasons = score_workflow("rust-exam-end-to-end", spec, "a cargo rust project", tokenize("a cargo rust project"))
    assert any("keyword:rust" in r or "keyword:cargo" in r for r in reasons)


def test_score_workflow_penalty_generic_vs_specialized():
    spec = _bare_spec()
    _, reasons = score_workflow("create-exam", spec, "create a java exam", tokenize("create a java exam"))
    assert any("penalty" in r for r in reasons)


def test_score_workflow_no_penalty_when_no_specialized_signal():
    spec = _bare_spec()
    _, reasons = score_workflow("create-exam", spec, "create an exam for students", tokenize("create an exam for students"))
    assert not any("penalty" in r for r in reasons)


def test_score_workflow_intent_hint_create():
    spec = _bare_spec()
    score, reasons = score_workflow("create-course", spec, "design a new course", tokenize("design a new course"))
    assert any("intent:create" in r for r in reasons)


# ---------------------------------------------------------------------------
# confidence_from_scores
# ---------------------------------------------------------------------------

def test_confidence_high_large_gap_and_high_score():
    assert confidence_from_scores(30, 10) == "high"


def test_confidence_medium_moderate_gap_and_score():
    assert confidence_from_scores(15, 12) == "medium"


def test_confidence_low_small_gap():
    assert confidence_from_scores(20, 19) == "low"


def test_confidence_low_low_top_score():
    assert confidence_from_scores(5, 0) == "low"


def test_confidence_boundary_medium_at_threshold():
    # top=10, gap=2: exactly at medium boundary
    assert confidence_from_scores(10, 8) == "medium"


# ---------------------------------------------------------------------------
# trigger_applies
# ---------------------------------------------------------------------------

def test_trigger_applies_cost_time_optimizer_on_fast():
    assert trigger_applies("cost-time-optimizer", "when latency", "run it fast", {}, False)


def test_trigger_applies_cost_time_optimizer_not_triggered():
    assert not trigger_applies("cost-time-optimizer", "when latency", "run it normally", {}, False)


def test_trigger_applies_academic_integrity_on_plagiarism():
    assert trigger_applies("academic-integrity-forensics", "check", "detect plagiarism", {}, False)


def test_trigger_applies_academic_integrity_not_triggered():
    assert not trigger_applies("academic-integrity-forensics", "check", "evaluate submissions", {}, False)


def test_trigger_applies_workflow_router_on_ambiguity():
    assert trigger_applies("workflow-router", "when ambiguous", "anything", {}, True)
    assert not trigger_applies("workflow-router", "when ambiguous", "anything", {}, False)


def test_trigger_applies_privacy_guard_on_gdpr():
    assert trigger_applies("privacy-guard", "run on pii", "check gdpr compliance", {}, False)


def test_trigger_applies_lms_exporter_on_moodle():
    assert trigger_applies("lms-exporter", "run for lms", "export to moodle", {}, False)


def test_trigger_applies_feedback_personalizer_on_keyword():
    assert trigger_applies("feedback-personalizer", "run for feedback", "generate per-student feedback", {}, False)


def test_trigger_applies_empty_trigger_returns_false():
    assert not trigger_applies("some-skill", "", "some request", {}, False)


def test_trigger_applies_skill_name_in_request():
    # Skill name in request triggers it when trigger string is non-empty
    assert trigger_applies(
        "cost-time-optimizer",
        "run when budget is constrained",
        "run cost-time-optimizer now",
        {},
        False,
    )


def test_trigger_applies_language_mode_condition(tmp_path):
    mission = {"language_mode": "primary-with-secondary-companions"}
    assert trigger_applies(
        "some-skill",
        "when language_mode is 'primary-with-secondary-companions'",
        "",
        mission,
        False,
    )


# ---------------------------------------------------------------------------
# evaluate_skip_conditions
# ---------------------------------------------------------------------------

def test_evaluate_skip_conditions_empty_returns_empty(tmp_path):
    result = evaluate_skip_conditions({}, tmp_path, None)
    assert result == []


def test_evaluate_skip_conditions_mission_exists_complete(tmp_path):
    mission_path = tmp_path / "mission.json"
    mission_path.write_text(
        json.dumps({"title": "Test", "level": "M1", "duration": "2h"}),
        encoding="utf-8",
    )
    conditions = {"some-skill": "Skip if mission.json exists and has required fields"}
    result = evaluate_skip_conditions(conditions, tmp_path, mission_path)
    assert "some-skill" in result


def test_evaluate_skip_conditions_mission_incomplete_not_applied(tmp_path):
    mission_path = tmp_path / "mission.json"
    mission_path.write_text(
        json.dumps({"title": "Test"}),  # missing level and duration
        encoding="utf-8",
    )
    conditions = {"some-skill": "Skip if mission.json exists and has required fields"}
    result = evaluate_skip_conditions(conditions, tmp_path, mission_path)
    assert "some-skill" not in result


def test_evaluate_skip_conditions_no_mission_path_not_applied(tmp_path):
    conditions = {"some-skill": "Skip if mission.json exists and has required fields"}
    result = evaluate_skip_conditions(conditions, tmp_path, None)
    assert "some-skill" not in result


def test_evaluate_skip_conditions_already_exists_condition(tmp_path):
    existing = tmp_path / "execution-plan.json"
    existing.write_text("{}", encoding="utf-8")
    conditions = {"some-skill": "Skip if execution-plan.json already exists"}
    result = evaluate_skip_conditions(conditions, tmp_path, None)
    assert "some-skill" in result


def test_evaluate_skip_conditions_already_exists_missing_file_not_applied(tmp_path):
    conditions = {"some-skill": "Skip if execution-plan.json already exists"}
    result = evaluate_skip_conditions(conditions, tmp_path, None)
    assert "some-skill" not in result

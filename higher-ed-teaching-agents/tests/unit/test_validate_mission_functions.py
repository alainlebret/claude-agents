from validate_mission import check_learning_outcomes, check_language_map


# ---------------------------------------------------------------------------
# check_learning_outcomes
# ---------------------------------------------------------------------------

def test_valid_outcomes_no_issues():
    errors, warnings = [], []
    check_learning_outcomes(
        ["Use fork to create a process", "Write a Makefile with an 'all' target"],
        errors, warnings,
    )
    assert errors == []
    assert warnings == []


def test_empty_list_is_error():
    errors, warnings = [], []
    check_learning_outcomes([], errors, warnings)
    assert any("empty" in e["message"] for e in errors)


def test_non_string_outcome_is_error():
    errors, warnings = [], []
    check_learning_outcomes([42], errors, warnings)
    assert any("not a string" in e["message"] for e in errors)


def test_vague_verb_understand_en():
    errors, warnings = [], []
    check_learning_outcomes(["Understand the fork system call"], errors, warnings)
    assert any("understand" in w["message"].lower() for w in warnings)


def test_vague_verb_know_en():
    errors, warnings = [], []
    check_learning_outcomes(["Know how to use fork and pipe"], errors, warnings)
    assert any("know" in w["message"].lower() for w in warnings)


def test_vague_verb_learn_en():
    errors, warnings = [], []
    check_learning_outcomes(["Learn the POSIX API"], errors, warnings)
    assert any("learn" in w["message"].lower() for w in warnings)


def test_vague_verb_comprendre_fr():
    errors, warnings = [], []
    check_learning_outcomes(["Comprendre le mécanisme des pipes"], errors, warnings)
    assert any("comprendre" in w["message"].lower() for w in warnings)


def test_vague_verb_savoir_fr():
    errors, warnings = [], []
    check_learning_outcomes(["Savoir utiliser fork et pipe"], errors, warnings)
    assert any("savoir" in w["message"].lower() for w in warnings)


def test_vague_verb_connaitre_fr():
    errors, warnings = [], []
    check_learning_outcomes(["Connaître l'API POSIX"], errors, warnings)
    assert any("connaître" in w["message"].lower() for w in warnings)


def test_action_verb_no_false_positive():
    errors, warnings = [], []
    check_learning_outcomes(
        ["Implement a supervised multi-process pipeline using fork and pipe"],
        errors, warnings,
    )
    assert errors == []
    assert warnings == []


def test_multiple_outcomes_mixed():
    errors, warnings = [], []
    check_learning_outcomes(
        ["Use fork correctly", "Understand signal handling"],
        errors, warnings,
    )
    assert errors == []
    assert len(warnings) == 1  # only the vague one
    assert "understand" in warnings[0]["message"].lower()


# ---------------------------------------------------------------------------
# check_language_map
# ---------------------------------------------------------------------------

def test_valid_language_map():
    warnings = []
    mission = {
        "language_mode": "primary-with-secondary-companions",
        "artifact_language_map": {"statement": "fr", "code": "en", "rubric": "fr"},
    }
    check_language_map(mission, warnings)
    assert warnings == []


def test_missing_artifact_language_map_warns():
    warnings = []
    mission = {"language_mode": "primary-with-secondary-companions"}
    check_language_map(mission, warnings)
    assert any("artifact_language_map" in w["message"] for w in warnings)


def test_invalid_language_code_warns():
    warnings = []
    mission = {
        "language_mode": "primary-with-secondary-companions",
        "artifact_language_map": {"statement": "de"},
    }
    check_language_map(mission, warnings)
    assert any("de" in w["message"] for w in warnings)


def test_multiple_invalid_codes():
    warnings = []
    mission = {
        "language_mode": "primary-with-secondary-companions",
        "artifact_language_map": {"statement": "de", "rubric": "es"},
    }
    check_language_map(mission, warnings)
    assert len(warnings) == 2


def test_single_mode_not_checked():
    warnings = []
    mission = {"language_mode": "single"}
    check_language_map(mission, warnings)
    assert warnings == []


def test_bilingual_mode_not_checked():
    warnings = []
    mission = {"language_mode": "bilingual"}
    check_language_map(mission, warnings)
    assert warnings == []

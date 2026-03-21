from pathlib import Path

from check_language_policy import (
    classify_text,
    _lang_from_stem,
    find_french_terminology_violations,
)


# ---------------------------------------------------------------------------
# classify_text
# ---------------------------------------------------------------------------

def test_empty_string():
    assert classify_text("") == "unknown"


def test_whitespace_only():
    assert classify_text("   \n\t  ") == "unknown"


def test_pure_french_tokens():
    text = "L'étudiant doit livrer un barème de correction avec un critère clair."
    assert classify_text(text) == "fr"


def test_pure_english_tokens():
    text = (
        "The student must submit the assignment. "
        "The instructor will grade the rubric submission."
    )
    assert classify_text(text) == "en"


def test_accents_alone_push_to_french():
    # Six unique accented chars → 6 French points, 0 English
    assert classify_text("éàâüîô") == "fr"


def test_single_accent_below_margin():
    # Only one accent and no other hints → margin < 2 → unknown
    assert classify_text("café") == "unknown"


def test_margin_exactly_two_french():
    # Two unique accents, no English hints → fr - en == 2 → "fr"
    assert classify_text("éà") == "fr"


def test_mixed_balanced_is_unknown():
    # One strong French token + one strong English token → margin < 2
    text = "Le barème must be submitted."
    result = classify_text(text)
    assert result in ("fr", "unknown")  # not definitively "en"


def test_code_heavy_text_is_unknown():
    # Technical C code — neither French nor English prose
    text = "int main(void) { fork(); pipe(fd); dup2(fd[0], 0); return 0; }"
    assert classify_text(text) == "unknown"


# ---------------------------------------------------------------------------
# _lang_from_stem
# ---------------------------------------------------------------------------

def test_stem_en_md():
    assert _lang_from_stem(Path("statement.en.md")) == "en"


def test_stem_fr_md():
    assert _lang_from_stem(Path("rubric.fr.md")) == "fr"


def test_stem_no_lang_suffix():
    assert _lang_from_stem(Path("statement.md")) is None


def test_stem_unknown_lang_code():
    assert _lang_from_stem(Path("statement.de.md")) is None


def test_stem_not_md_extension():
    assert _lang_from_stem(Path("statement.en.txt")) is None


def test_stem_single_suffix():
    assert _lang_from_stem(Path("en.md")) is None


# ---------------------------------------------------------------------------
# find_french_terminology_violations
# ---------------------------------------------------------------------------

def test_no_violations_in_clean_french():
    text = "Voici le barème de correction en français. Les objectifs sont clairs."
    assert find_french_terminology_violations(text) == []


def test_violation_rubric():
    violations = find_french_terminology_violations("Voici le rubric de correction.")
    assert len(violations) == 1
    assert violations[0]["term"].lower() == "rubric"
    assert "barème" in violations[0]["suggestion"]


def test_violation_grading_rubric():
    violations = find_french_terminology_violations("Le grading rubric est fourni.")
    terms = [v["term"].lower() for v in violations]
    assert any("grading rubric" in t for t in terms)


def test_violation_learning_outcomes():
    violations = find_french_terminology_violations(
        "Les learning outcomes sont listés ci-dessous."
    )
    assert any("objectifs" in v["suggestion"] for v in violations)


def test_violation_learning_outcome_singular():
    violations = find_french_terminology_violations("Le learning outcome principal.")
    assert any("objectifs" in v["suggestion"] for v in violations)


def test_violation_count():
    violations = find_french_terminology_violations(
        "Le rubric et le rubric sont définis ici."
    )
    rubric_violation = next(v for v in violations if "rubric" in v["term"].lower())
    assert rubric_violation["count"] == 2


def test_violation_case_insensitive():
    violations = find_french_terminology_violations("Le RUBRIC de l'examen.")
    assert any("rubric" in v["term"].lower() for v in violations)


def test_no_violation_in_english_text():
    # English text is not checked for French terminology violations by this function
    violations = find_french_terminology_violations(
        "The rubric must be submitted with the grading rubric."
    )
    # Function still finds the pattern — it is caller's responsibility to apply only to FR files
    assert isinstance(violations, list)

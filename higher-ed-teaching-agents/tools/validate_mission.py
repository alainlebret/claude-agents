#!/usr/bin/env python3
"""
Pre-flight validator for mission.json.
Run before any workflow to catch structural and semantic errors early.
"""
import argparse
import json
import sys
from pathlib import Path

VALID_LEVELS = {"L1", "L2", "L3", "M1", "M2", "professional"}
VALID_EVAL_MODES = {"machine exam", "written exam", "tp", "project", "oral", "take-home", "quiz"}
VALID_LANGUAGE_MODES = {"single", "primary-with-secondary-companions", "bilingual"}
VALID_LANGUAGES = {"fr", "en"}

VAGUE_VERBS = {
    "understand", "know", "learn", "appreciate", "be aware", "be familiar",
    "comprendre", "savoir", "connaître", "apprécier", "être conscient",
    "être familier", "maîtriser de manière générale"
}

# Canonical field names; aliases are checked separately with a deprecation warning.
REQUIRED_FIELDS = [
    "title", "level", "duration"
]

# Fields that accept an alias (canonical -> alias)
FIELD_ALIASES = {
    "learning_outcomes": "learning_objectives",
    "evaluation_mode": "format",
}

RECOMMENDED_FIELDS = [
    "audience", "context", "prerequisites", "constraints", "deliverables"
]


def error(errors, msg):
    errors.append({"severity": "error", "message": msg})


def warning(warnings, msg):
    warnings.append({"severity": "warning", "message": msg})


def check_learning_outcomes(outcomes, errors, warnings):
    if not outcomes:
        error(errors, "'learning_outcomes' is empty. Add at least one observable outcome.")
        return
    for i, outcome in enumerate(outcomes):
        if not isinstance(outcome, str):
            error(errors, f"learning_outcomes[{i}] is not a string.")
            continue
        low = outcome.lower()
        for vague in VAGUE_VERBS:
            if low.startswith(vague) or f" {vague} " in low:
                warning(warnings,
                    f"learning_outcomes[{i}] starts with a vague verb ('{vague}'). "
                    f"Replace with an observable verb (e.g. implement, write, configure, analyse).\n"
                    f"  → \"{outcome}\"")
                break


def check_language_map(mission, warnings):
    lang_mode = mission.get("language_mode")
    if lang_mode == "primary-with-secondary-companions":
        art_map = mission.get("artifact_language_map")
        if not art_map:
            warning(warnings,
                "'language_mode' is 'primary-with-secondary-companions' but 'artifact_language_map' is missing. "
                "Add it so check_language_policy.py can validate artifact languages.")
            return
        for key, lang in art_map.items():
            if lang not in VALID_LANGUAGES:
                warning(warnings,
                    f"artifact_language_map['{key}'] = '{lang}' is not a recognised language code "
                    f"({', '.join(sorted(VALID_LANGUAGES))}).")


def validate(mission_path: Path):
    errors = []
    warnings = []

    if not mission_path.exists():
        error(errors, f"File not found: {mission_path}")
        return errors, warnings

    try:
        mission = json.loads(mission_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        error(errors, f"Invalid JSON: {exc}")
        return errors, warnings

    if not isinstance(mission, dict):
        error(errors, "mission.json must be a JSON object, not a list or scalar.")
        return errors, warnings

    # Required fields (strict)
    for field in REQUIRED_FIELDS:
        if field not in mission or mission[field] in (None, "", [], {}):
            error(errors, f"Required field '{field}' is missing or empty.")

    # Required fields with aliases
    for canonical, alias in FIELD_ALIASES.items():
        if mission.get(canonical) in (None, "", [], {}) and mission.get(alias) in (None, "", [], {}):
            error(errors,
                f"Required field '{canonical}' (or its alias '{alias}') is missing or empty.")
        elif canonical in mission and alias in mission:
            warning(warnings,
                f"Fields '{canonical}' and '{alias}' are both present. "
                f"'{alias}' is a deprecated alias — remove it and keep only '{canonical}'.")
        elif canonical not in mission and alias in mission:
            warning(warnings,
                f"Field '{alias}' is a deprecated alias for '{canonical}'. "
                f"Consider renaming it in mission.json for future compatibility.")

    # Recommended fields
    for field in RECOMMENDED_FIELDS:
        if field not in mission or mission[field] in (None, "", [], {}):
            warning(warnings, f"Recommended field '{field}' is missing or empty.")

    # level
    level = mission.get("level")
    if level and level not in VALID_LEVELS:
        error(errors,
            f"'level' = '{level}' is not a valid value. "
            f"Accepted: {', '.join(sorted(VALID_LEVELS))}.")

    # evaluation_mode (or its alias 'format')
    mode = mission.get("evaluation_mode") or mission.get("format")
    if mode and mode not in VALID_EVAL_MODES:
        warning(warnings,
            f"'evaluation_mode' = '{mode}' is not a standard value. "
            f"Standard values: {', '.join(sorted(VALID_EVAL_MODES))}.")

    # learning_outcomes (or its alias 'learning_objectives')
    if mission.get("learning_outcomes") and mission.get("learning_objectives"):
        warning(warnings,
            "Both 'learning_outcomes' and 'learning_objectives' are present. "
            "Remove 'learning_objectives' (deprecated alias) and keep only 'learning_outcomes'.")
    outcomes = mission.get("learning_outcomes") or mission.get("learning_objectives")
    if isinstance(outcomes, list):
        check_learning_outcomes(outcomes, errors, warnings)

    # language fields
    lang_mode = mission.get("language_mode")
    if lang_mode and lang_mode not in VALID_LANGUAGE_MODES:
        warning(warnings,
            f"'language_mode' = '{lang_mode}' is not a standard value. "
            f"Standard values: {', '.join(sorted(VALID_LANGUAGE_MODES))}.")

    lang = mission.get("language")
    if lang and lang not in VALID_LANGUAGES:
        warning(warnings,
            f"'language' = '{lang}' is not a recognised language code "
            f"({', '.join(sorted(VALID_LANGUAGES))}).")

    if lang_mode:
        check_language_map(mission, warnings)

    # duration sanity
    duration = mission.get("duration")
    if duration and not any(c.isdigit() for c in str(duration)):
        warning(warnings,
            f"'duration' = '{duration}' contains no numeric value. "
            "Use a format like '2h', '3 weeks', '90 min'.")

    return errors, warnings


def main():
    parser = argparse.ArgumentParser(
        description="Validate mission.json before running a workflow."
    )
    parser.add_argument("--mission", required=True, help="Path to mission.json")
    parser.add_argument("--output", help="Optional: write JSON report to this path")
    args = parser.parse_args()

    mission_path = Path(args.mission)
    errors, warnings = validate(mission_path)

    report = {
        "mission": str(mission_path),
        "errors": errors,
        "warnings": warnings,
        "overall_status": "fail" if errors else ("review" if warnings else "pass")
    }

    if args.output:
        Path(args.output).write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    # Human-readable output
    if errors:
        print(f"\n[FAIL] {mission_path.name} — {len(errors)} error(s), {len(warnings)} warning(s)\n")
        for e in errors:
            print(f"  ERROR   {e['message']}")
        for w in warnings:
            print(f"  WARNING {w['message']}")
        print()
        sys.exit(1)
    elif warnings:
        print(f"\n[REVIEW] {mission_path.name} — 0 errors, {len(warnings)} warning(s)\n")
        for w in warnings:
            print(f"  WARNING {w['message']}")
        print()
        sys.exit(0)
    else:
        print(f"\n[PASS] {mission_path.name} — mission is valid.\n")
        sys.exit(0)


if __name__ == "__main__":
    main()

import json
import pytest
from pathlib import Path
from unittest.mock import patch

from validate_mission import validate, main


def write_mission(path: Path, data: dict):
    path.write_text(json.dumps(data), encoding="utf-8")


VALID_MISSION = {
    "title": "Machine exam in C/POSIX",
    "level": "M1",
    "duration": "2h",
    "evaluation_mode": "machine exam",
    "learning_outcomes": ["Use fork to create a supervised multi-process pipeline"],
    "audience": "M1 CS students",
    "context": "SE5 course",
    "prerequisites": ["fork, pipe"],
    "constraints": ["No internet"],
    "deliverables": ["supervisor.c"],
}


# ---------------------------------------------------------------------------
# Happy path
# ---------------------------------------------------------------------------

def test_valid_mission_no_errors(tmp_path):
    p = tmp_path / "mission.json"
    write_mission(p, VALID_MISSION)
    errors, warnings = validate(p)
    assert errors == []


# ---------------------------------------------------------------------------
# Required fields
# ---------------------------------------------------------------------------

def test_missing_title_is_error(tmp_path):
    p = tmp_path / "mission.json"
    m = {**VALID_MISSION}
    del m["title"]
    write_mission(p, m)
    errors, _ = validate(p)
    assert any("title" in e["message"] for e in errors)


def test_missing_level_is_error(tmp_path):
    p = tmp_path / "mission.json"
    m = {**VALID_MISSION}
    del m["level"]
    write_mission(p, m)
    errors, _ = validate(p)
    assert any("level" in e["message"] for e in errors)


def test_missing_duration_is_error(tmp_path):
    p = tmp_path / "mission.json"
    m = {**VALID_MISSION}
    del m["duration"]
    write_mission(p, m)
    errors, _ = validate(p)
    assert any("duration" in e["message"] for e in errors)


def test_missing_learning_outcomes_is_error(tmp_path):
    p = tmp_path / "mission.json"
    m = {**VALID_MISSION}
    del m["learning_outcomes"]
    write_mission(p, m)
    errors, _ = validate(p)
    assert any("learning_outcomes" in e["message"] for e in errors)


# ---------------------------------------------------------------------------
# Level enum
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("level", ["L1", "L2", "L3", "M1", "M2", "professional"])
def test_all_valid_levels_accepted(tmp_path, level):
    p = tmp_path / "mission.json"
    write_mission(p, {**VALID_MISSION, "level": level})
    errors, _ = validate(p)
    level_errors = [e for e in errors if "level" in e["message"]]
    assert level_errors == []


def test_invalid_level_is_error(tmp_path):
    p = tmp_path / "mission.json"
    write_mission(p, {**VALID_MISSION, "level": "PhD"})
    errors, _ = validate(p)
    assert any("level" in e["message"] for e in errors)


# ---------------------------------------------------------------------------
# Field aliases
# ---------------------------------------------------------------------------

def test_learning_objectives_alias_warns_deprecated(tmp_path):
    p = tmp_path / "mission.json"
    m = {**VALID_MISSION}
    del m["learning_outcomes"]
    m["learning_objectives"] = ["Use fork to create a process"]
    write_mission(p, m)
    errors, warnings = validate(p)
    assert not any("learning_outcomes" in e["message"] and "missing" in e["message"] for e in errors)
    assert any("deprecated" in w["message"] for w in warnings)


def test_format_alias_accepted(tmp_path):
    p = tmp_path / "mission.json"
    m = {**VALID_MISSION}
    del m["evaluation_mode"]
    m["format"] = "machine exam"
    write_mission(p, m)
    errors, warnings = validate(p)
    assert not any("evaluation_mode" in e["message"] and "missing" in e["message"] for e in errors)
    assert any("deprecated" in w["message"] for w in warnings)


# ---------------------------------------------------------------------------
# Evaluation mode
# ---------------------------------------------------------------------------

def test_invalid_evaluation_mode_warns(tmp_path):
    p = tmp_path / "mission.json"
    write_mission(p, {**VALID_MISSION, "evaluation_mode": "hackathon"})
    _, warnings = validate(p)
    assert any("evaluation_mode" in w["message"] for w in warnings)


@pytest.mark.parametrize("mode", ["machine exam", "written exam", "tp", "project", "oral", "take-home", "quiz"])
def test_all_valid_evaluation_modes_accepted(tmp_path, mode):
    p = tmp_path / "mission.json"
    write_mission(p, {**VALID_MISSION, "evaluation_mode": mode})
    _, warnings = validate(p)
    assert not any("evaluation_mode" in w["message"] for w in warnings)


# ---------------------------------------------------------------------------
# Duration
# ---------------------------------------------------------------------------

def test_duration_without_digits_warns(tmp_path):
    p = tmp_path / "mission.json"
    write_mission(p, {**VALID_MISSION, "duration": "short time"})
    _, warnings = validate(p)
    assert any("duration" in w["message"] for w in warnings)


def test_duration_with_digits_passes(tmp_path):
    for dur in ["2h", "90 min", "3 weeks", "120"]:
        p = tmp_path / "mission.json"
        write_mission(p, {**VALID_MISSION, "duration": dur})
        _, warnings = validate(p)
        assert not any("duration" in w["message"] for w in warnings)


# ---------------------------------------------------------------------------
# Recommended fields
# ---------------------------------------------------------------------------

def test_missing_recommended_fields_warn(tmp_path):
    p = tmp_path / "mission.json"
    minimal = {"title": "T", "level": "M1", "duration": "2h", "learning_outcomes": ["Use fork"]}
    write_mission(p, minimal)
    _, warnings = validate(p)
    for field in ("audience", "context", "prerequisites", "constraints", "deliverables"):
        assert any(field in w["message"] for w in warnings), f"Missing warning for '{field}'"


# ---------------------------------------------------------------------------
# File format errors
# ---------------------------------------------------------------------------

def test_invalid_json_is_error(tmp_path):
    p = tmp_path / "mission.json"
    p.write_text("not valid json", encoding="utf-8")
    errors, _ = validate(p)
    assert any("Invalid JSON" in e["message"] for e in errors)


def test_json_array_is_error(tmp_path):
    p = tmp_path / "mission.json"
    p.write_text("[]", encoding="utf-8")
    errors, _ = validate(p)
    assert any("object" in e["message"] for e in errors)


def test_file_not_found_is_error(tmp_path):
    errors, _ = validate(tmp_path / "nonexistent.json")
    assert any("not found" in e["message"].lower() for e in errors)


# ---------------------------------------------------------------------------
# --output flag
# ---------------------------------------------------------------------------

def test_output_flag_writes_json_report(tmp_path):
    mission_file = tmp_path / "mission.json"
    write_mission(mission_file, VALID_MISSION)
    output_file = tmp_path / "report.json"

    with patch("sys.argv", ["validate_mission", "--mission", str(mission_file), "--output", str(output_file)]):
        with pytest.raises(SystemExit) as exc_info:
            main()
        assert exc_info.value.code == 0

    report = json.loads(output_file.read_text())
    assert report["overall_status"] == "pass"
    assert report["errors"] == []


def test_main_exits_1_on_errors(tmp_path):
    mission_file = tmp_path / "mission.json"
    write_mission(mission_file, {"level": "M1"})  # missing title, duration, learning_outcomes

    with patch("sys.argv", ["validate_mission", "--mission", str(mission_file)]):
        with pytest.raises(SystemExit) as exc_info:
            main()
        assert exc_info.value.code == 1

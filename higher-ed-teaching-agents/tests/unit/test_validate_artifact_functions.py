from pathlib import Path

from validate_artifact import error, warning, require_string, require_list, infer_type


# ---------------------------------------------------------------------------
# error / warning helpers
# ---------------------------------------------------------------------------

def test_error_appends_correct_structure():
    errors = []
    error(errors, "something went wrong")
    assert errors == [{"severity": "error", "message": "something went wrong"}]


def test_warning_appends_correct_structure():
    warnings = []
    warning(warnings, "might be wrong")
    assert warnings == [{"severity": "warning", "message": "might be wrong"}]


def test_multiple_errors_accumulate():
    errors = []
    error(errors, "first")
    error(errors, "second")
    assert len(errors) == 2


# ---------------------------------------------------------------------------
# require_string
# ---------------------------------------------------------------------------

def test_require_string_valid():
    errors, warnings = [], []
    val = require_string({"field": "hello"}, "field", errors, warnings)
    assert val == "hello"
    assert errors == []
    assert warnings == []


def test_require_string_missing_is_error():
    errors, warnings = [], []
    require_string({}, "field", errors, warnings)
    assert any("missing" in e["message"] for e in errors)


def test_require_string_empty_is_error():
    errors, warnings = [], []
    require_string({"field": ""}, "field", errors, warnings)
    assert any("empty" in e["message"] for e in errors)


def test_require_string_whitespace_is_error():
    errors, warnings = [], []
    require_string({"field": "   "}, "field", errors, warnings)
    assert any("empty" in e["message"] for e in errors)


def test_require_string_empty_with_warn_only():
    errors, warnings = [], []
    require_string({"field": ""}, "field", errors, warnings, warn_empty=True)
    assert errors == []
    assert any("empty" in w["message"] for w in warnings)


def test_require_string_wrong_type_is_error():
    errors, warnings = [], []
    require_string({"field": 42}, "field", errors, warnings)
    assert any("string" in e["message"] for e in errors)


def test_require_string_list_type_is_error():
    errors, warnings = [], []
    require_string({"field": ["a"]}, "field", errors, warnings)
    assert any("string" in e["message"] for e in errors)


# ---------------------------------------------------------------------------
# require_list
# ---------------------------------------------------------------------------

def test_require_list_valid():
    errors = []
    val = require_list({"field": ["a", "b"]}, "field", errors)
    assert val == ["a", "b"]
    assert errors == []


def test_require_list_missing_is_error():
    errors = []
    require_list({}, "field", errors)
    assert any("missing" in e["message"] for e in errors)


def test_require_list_empty_not_allowed_is_error():
    errors = []
    require_list({"field": []}, "field", errors)
    assert any("empty" in e["message"] for e in errors)


def test_require_list_empty_allowed():
    errors = []
    val = require_list({"field": []}, "field", errors, allow_empty=True)
    assert val == []
    assert errors == []


def test_require_list_wrong_type_is_error():
    errors = []
    require_list({"field": "not a list"}, "field", errors)
    assert any("array" in e["message"] for e in errors)


def test_require_list_dict_type_is_error():
    errors = []
    require_list({"field": {"a": 1}}, "field", errors)
    assert any("array" in e["message"] for e in errors)


# ---------------------------------------------------------------------------
# infer_type
# ---------------------------------------------------------------------------

def test_infer_workflow_spec():
    assert infer_type(Path("workflow-spec.json")) == "workflow-spec"


def test_infer_execution_plan():
    assert infer_type(Path("execution-plan.json")) == "execution-plan"


def test_infer_run_manifest():
    assert infer_type(Path("run-manifest.json")) == "run-manifest"


def test_infer_quality_report():
    assert infer_type(Path("quality-report.json")) == "quality-report"


def test_infer_unknown_filename():
    assert infer_type(Path("something-else.json")) is None


def test_infer_uses_filename_only_not_full_path():
    assert infer_type(Path("/some/deep/path/workflow-spec.json")) == "workflow-spec"


def test_infer_mission_json_is_unknown():
    assert infer_type(Path("mission.json")) is None


# ---------------------------------------------------------------------------
# validate_workflow_spec: optional_extensions consistency
# ---------------------------------------------------------------------------

from validate_artifact import validate_workflow_spec


def _minimal_spec(**overrides):
    base = {
        "workflow_id": "test-wf",
        "description": "A test workflow",
        "input_contract": ["mission.json"],
        "required_skills": ["pedagogical-mission-framer"],
        "execution_order": ["pedagogical-mission-framer"],
        "artifacts_expected": ["mission.json", "quality-report.json", "run-manifest.json"],
        "optional_skills": [],
        "optional_extensions": {},
        "quality_gates": [],
    }
    base.update(overrides)
    return base


def test_optional_extensions_key_not_in_optional_skills_is_error():
    errors, warnings = [], []
    spec = _minimal_spec(
        optional_skills=["workflow-router"],
        optional_extensions={"workflow-router": "Run first.", "cost-time-optimizer": "Run when fast."},
    )
    validate_workflow_spec(spec, errors, warnings)
    assert any("cost-time-optimizer" in e["message"] for e in errors)


def test_optional_extensions_keys_subset_of_optional_skills_is_valid():
    errors, warnings = [], []
    spec = _minimal_spec(
        optional_skills=["workflow-router", "cost-time-optimizer"],
        optional_extensions={
            "workflow-router": "Run first.",
            "cost-time-optimizer": "Run when budget is constrained.",
        },
    )
    validate_workflow_spec(spec, errors, warnings)
    ext_errors = [e for e in errors if "optional_extensions" in e["message"]]
    assert ext_errors == []


def test_optional_extensions_not_a_dict_is_error():
    errors, warnings = [], []
    spec = _minimal_spec(optional_extensions=["workflow-router"])
    validate_workflow_spec(spec, errors, warnings)
    assert any("optional_extensions" in e["message"] for e in errors)

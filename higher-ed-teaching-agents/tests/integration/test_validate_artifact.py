from validate_artifact import (
    validate_workflow_spec,
    validate_execution_plan,
    validate_run_manifest,
    validate_quality_report,
)

# Real skill that exists in the project
REAL_SKILL = "exam-and-assessment-designer"

VALID_WORKFLOW_SPEC = {
    "workflow_id": "test-wf",
    "description": "Test workflow",
    "input_contract": ["mission.json"],
    "required_skills": [REAL_SKILL],
    "execution_order": [REAL_SKILL],
    "artifacts_expected": ["quality-report.json", "run-manifest.json"],
    "quality_gates": [],
}


# ---------------------------------------------------------------------------
# workflow-spec
# ---------------------------------------------------------------------------

def test_valid_workflow_spec_no_errors():
    errors, warnings = [], []
    validate_workflow_spec(VALID_WORKFLOW_SPEC, errors, warnings)
    assert errors == []


def test_workflow_spec_missing_workflow_id():
    doc = {**VALID_WORKFLOW_SPEC}
    del doc["workflow_id"]
    errors, warnings = [], []
    validate_workflow_spec(doc, errors, warnings)
    assert any("workflow_id" in e["message"] for e in errors)


def test_workflow_spec_missing_description():
    doc = {**VALID_WORKFLOW_SPEC}
    del doc["description"]
    errors, warnings = [], []
    validate_workflow_spec(doc, errors, warnings)
    assert any("description" in e["message"] for e in errors)


def test_workflow_spec_duplicate_execution_order():
    doc = {**VALID_WORKFLOW_SPEC,
           "required_skills": [REAL_SKILL],
           "execution_order": [REAL_SKILL, REAL_SKILL]}
    errors, warnings = [], []
    validate_workflow_spec(doc, errors, warnings)
    assert any("duplicate" in e["message"] for e in errors)


def test_workflow_spec_skill_not_in_required_skills():
    doc = {**VALID_WORKFLOW_SPEC,
           "required_skills": [REAL_SKILL],
           "execution_order": ["rubric-builder"]}  # not in required_skills
    errors, warnings = [], []
    validate_workflow_spec(doc, errors, warnings)
    assert any("required_skills" in e["message"] for e in errors)


def test_workflow_spec_missing_quality_report_warns():
    doc = {**VALID_WORKFLOW_SPEC,
           "artifacts_expected": ["run-manifest.json"]}  # quality-report.json missing
    errors, warnings = [], []
    validate_workflow_spec(doc, errors, warnings)
    assert any("quality-report.json" in w["message"] for w in warnings)


def test_workflow_spec_missing_run_manifest_warns():
    doc = {**VALID_WORKFLOW_SPEC,
           "artifacts_expected": ["quality-report.json"]}
    errors, warnings = [], []
    validate_workflow_spec(doc, errors, warnings)
    assert any("run-manifest.json" in w["message"] for w in warnings)


def test_workflow_spec_non_kebab_case_workflow_id_warns():
    doc = {**VALID_WORKFLOW_SPEC, "workflow_id": "TestWorkflow"}
    errors, warnings = [], []
    validate_workflow_spec(doc, errors, warnings)
    assert any("kebab" in w["message"] for w in warnings)


def test_workflow_spec_gate_duplicate_id_is_error():
    doc = {**VALID_WORKFLOW_SPEC, "quality_gates": [
        {"id": "QG1", "label": "a", "type": "manual_attestation", "severity": "required", "params": {}},
        {"id": "QG1", "label": "b", "type": "manual_attestation", "severity": "required", "params": {}},
    ]}
    errors, warnings = [], []
    validate_workflow_spec(doc, errors, warnings)
    assert any("duplicate" in e["message"] and "QG1" in e["message"] for e in errors)


def test_workflow_spec_gate_invalid_type_is_error():
    doc = {**VALID_WORKFLOW_SPEC, "quality_gates": [
        {"id": "QG1", "label": "a", "type": "bad_type", "severity": "required", "params": {}},
    ]}
    errors, warnings = [], []
    validate_workflow_spec(doc, errors, warnings)
    assert any("bad_type" in e["message"] for e in errors)


def test_workflow_spec_command_timeout_exceeds_max_is_error():
    doc = {**VALID_WORKFLOW_SPEC, "quality_gates": [
        {"id": "QG1", "label": "a", "type": "command_exit_zero", "severity": "required",
         "params": {"cmd": ["cmake", "--build", "."], "timeout_sec": 9999}},
    ]}
    errors, warnings = [], []
    validate_workflow_spec(doc, errors, warnings)
    assert any("timeout" in e["message"].lower() for e in errors)


# ---------------------------------------------------------------------------
# execution-plan
# ---------------------------------------------------------------------------

VALID_EXECUTION_PLAN = {
    "workflow_id": "test-wf",
    "mission_file": "mission.json",
    "skills_in_order": [REAL_SKILL],
    "artifacts_expected": ["quality-report.json", "run-manifest.json"],
}


def test_valid_execution_plan_no_errors():
    errors, warnings = [], []
    validate_execution_plan(VALID_EXECUTION_PLAN, errors, warnings)
    assert errors == []


def test_execution_plan_missing_workflow_id():
    doc = {**VALID_EXECUTION_PLAN}
    del doc["workflow_id"]
    errors, warnings = [], []
    validate_execution_plan(doc, errors, warnings)
    assert any("workflow_id" in e["message"] for e in errors)


def test_execution_plan_missing_mission_file():
    doc = {**VALID_EXECUTION_PLAN}
    del doc["mission_file"]
    errors, warnings = [], []
    validate_execution_plan(doc, errors, warnings)
    assert any("mission_file" in e["message"] for e in errors)


# ---------------------------------------------------------------------------
# run-manifest
# ---------------------------------------------------------------------------

VALID_RUN_MANIFEST = {
    "run_id": "RUN-TEST-WF-20260101T120000Z-abc12345",
    "workflow_id": "test-wf",
    "status": "pass",
    "skills_used": [],
    "artifacts_in": [],
    "artifacts_out": [],
    "quality_gates": [],
    "completed_at": "2026-01-01T12:00:00Z",
}


def test_valid_run_manifest_no_errors():
    errors, warnings = [], []
    validate_run_manifest(VALID_RUN_MANIFEST, errors, warnings)
    assert errors == []


def test_run_manifest_invalid_status_good_is_error():
    doc = {**VALID_RUN_MANIFEST, "status": "good"}
    errors, warnings = [], []
    validate_run_manifest(doc, errors, warnings)
    assert any("good" in e["message"] for e in errors)


def test_run_manifest_malformed_run_id_warns():
    doc = {**VALID_RUN_MANIFEST, "run_id": "INVALID-FORMAT"}
    errors, warnings = [], []
    validate_run_manifest(doc, errors, warnings)
    assert any("run_id" in w["message"] for w in warnings)


def test_run_manifest_valid_run_id_formats():
    for run_id in [
        "RUN-TEST-WF-20260101T120000Z",
        "RUN-TEST-WF-20260101T120000Z-abc12345",
    ]:
        errors, warnings = [], []
        validate_run_manifest({**VALID_RUN_MANIFEST, "run_id": run_id}, errors, warnings)
        run_id_warnings = [w for w in warnings if "run_id" in w["message"]]
        assert run_id_warnings == [], f"run_id '{run_id}' should be valid"


def test_run_manifest_missing_status_is_error():
    doc = {**VALID_RUN_MANIFEST}
    del doc["status"]
    errors, warnings = [], []
    validate_run_manifest(doc, errors, warnings)
    assert any("status" in e["message"] for e in errors)


# ---------------------------------------------------------------------------
# quality-report
# ---------------------------------------------------------------------------

VALID_QUALITY_REPORT = {
    "artifact": "test-example",
    "workflow_id": "test-wf",
    "programmatic_checks": [{"id": "PC-1", "status": "pass", "note": "all good"}],
    "rubric_checks": [],
    "llm_audit_checks": [],
    "overall_status": "pass",
}


def test_valid_quality_report_no_errors():
    errors, warnings = [], []
    validate_quality_report(VALID_QUALITY_REPORT, errors, warnings)
    assert errors == []


def test_quality_report_invalid_check_status_is_error():
    doc = {**VALID_QUALITY_REPORT,
           "programmatic_checks": [{"id": "PC-1", "status": "invalid", "note": "x"}]}
    errors, warnings = [], []
    validate_quality_report(doc, errors, warnings)
    assert any("invalid" in e["message"] for e in errors)


def test_quality_report_missing_overall_status_is_error():
    doc = {**VALID_QUALITY_REPORT}
    del doc["overall_status"]
    errors, warnings = [], []
    validate_quality_report(doc, errors, warnings)
    assert any("overall_status" in e["message"] for e in errors)


def test_quality_report_legacy_example_field_accepted():
    doc = {k: v for k, v in VALID_QUALITY_REPORT.items() if k != "artifact"}
    doc["example"] = "test-example"  # legacy field name
    errors, warnings = [], []
    validate_quality_report(doc, errors, warnings)
    # Should not error on the artifact field — legacy alias accepted
    artifact_errors = [e for e in errors if "artifact" in e["message"] and "missing" in e["message"]]
    assert artifact_errors == []


def test_quality_report_check_status_running_is_error():
    # "running" is valid for run-manifest but not for quality-report checks
    doc = {**VALID_QUALITY_REPORT,
           "programmatic_checks": [{"id": "PC-1", "status": "running", "note": "x"}]}
    errors, warnings = [], []
    validate_quality_report(doc, errors, warnings)
    assert any("running" in e["message"] for e in errors)

#!/usr/bin/env python3
"""
Schema validator for workflow-spec.json, execution-plan.json,
run-manifest.json, and quality-report.json.

Usage:
  python3 tools/validate_artifact.py --file <path> [--type <type>] [--output <report.json>]

Types: workflow-spec | execution-plan | run-manifest | quality-report
If --type is omitted, the type is inferred from the filename.
"""
import argparse
import json
import re
import sys
from functools import lru_cache
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / "skills"

VALID_STATUSES = {"pass", "review", "fail", "running"}
VALID_COMPLETED_STATUSES = {"pass", "review", "fail"}
VALID_GATE_TYPES = {"artifact_exists", "directory_nonempty", "json_field_equals", "threshold_max", "command_exit_zero", "manual_attestation"}
VALID_GATE_SEVERITIES = {"required", "warning"}
MAX_GATE_TIMEOUT_SEC = 300
RUN_ID_PATTERN = re.compile(r"^RUN-.+-\d{8}T\d{6}Z(-[0-9a-f]+)?$")

# All known skill names derived from the skills/ directory at validation time.
# Cached so repeated calls within the same process do not re-scan the filesystem.
@lru_cache(maxsize=1)
def known_skills() -> frozenset:
    if not SKILLS_DIR.exists():
        return frozenset()
    return frozenset(p.name for p in SKILLS_DIR.iterdir() if p.is_dir())


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def error(errors, msg):
    errors.append({"severity": "error", "message": msg})


def warning(warnings, msg):
    warnings.append({"severity": "warning", "message": msg})


def require_string(obj, field, errors, warnings, *, warn_empty=False):
    val = obj.get(field)
    if val is None:
        error(errors, f"Required field '{field}' is missing.")
        return None
    if not isinstance(val, str):
        error(errors, f"Field '{field}' must be a string, got {type(val).__name__}.")
        return None
    if not val.strip():
        if warn_empty:
            warning(warnings, f"Field '{field}' is present but empty.")
        else:
            error(errors, f"Required field '{field}' is empty.")
    return val


def require_list(obj, field, errors, *, allow_empty=False):
    val = obj.get(field)
    if val is None:
        error(errors, f"Required field '{field}' is missing.")
        return None
    if not isinstance(val, list):
        error(errors, f"Field '{field}' must be an array, got {type(val).__name__}.")
        return None
    if not allow_empty and len(val) == 0:
        error(errors, f"Required field '{field}' must not be empty.")
    return val


# ---------------------------------------------------------------------------
# workflow-spec.json
# ---------------------------------------------------------------------------

def validate_workflow_spec(doc: dict, errors: list, warnings: list):
    skills = known_skills()

    workflow_id = require_string(doc, "workflow_id", errors, warnings)
    require_string(doc, "description", errors, warnings)

    input_contract = require_list(doc, "input_contract", errors)
    if isinstance(input_contract, list) and "mission.json" not in input_contract:
        warning(warnings, "'input_contract' does not include 'mission.json'.")

    required_skills = require_list(doc, "required_skills", errors) or []
    execution_order = require_list(doc, "execution_order", errors) or []
    artifacts_expected = require_list(doc, "artifacts_expected", errors) or []

    # execution_order must be a subset of required_skills
    for skill in execution_order:
        if not isinstance(skill, str):
            error(errors, f"'execution_order' contains a non-string entry: {skill!r}.")
            continue
        if skill not in required_skills:
            error(errors, f"'execution_order' skill '{skill}' is not listed in 'required_skills'.")
        if skills and skill not in skills:
            error(errors, f"Skill '{skill}' (execution_order) does not exist in skills/.")

    # required_skills all exist
    for skill in required_skills:
        if not isinstance(skill, str):
            error(errors, f"'required_skills' contains a non-string entry: {skill!r}.")
            continue
        if skills and skill not in skills:
            error(errors, f"Skill '{skill}' (required_skills) does not exist in skills/.")

    # No duplicates in execution_order
    seen = set()
    for skill in execution_order:
        if skill in seen:
            error(errors, f"'execution_order' contains duplicate skill '{skill}'.")
        seen.add(skill)

    # optional_skills exist
    optional_skills = doc.get("optional_skills", [])
    if not isinstance(optional_skills, list):
        error(errors, "'optional_skills' must be an array.")
        optional_skills = []
    for skill in optional_skills:
        if isinstance(skill, str) and skills and skill not in skills:
            error(errors, f"Skill '{skill}' (optional_skills) does not exist in skills/.")

    # optional_extensions keys must be in optional_skills
    optional_extensions = doc.get("optional_extensions", {})
    if not isinstance(optional_extensions, dict):
        error(errors, "'optional_extensions' must be an object.")
    else:
        for skill in optional_extensions:
            if skill not in optional_skills:
                error(errors,
                      f"'optional_extensions' key '{skill}' is not listed in 'optional_skills'.")

    # artifacts_expected should include the mandatory sentinel files
    for sentinel in ("quality-report.json", "run-manifest.json"):
        if sentinel not in artifacts_expected:
            warning(warnings, f"'artifacts_expected' does not include '{sentinel}'.")

    # quality_gates
    gates = doc.get("quality_gates")
    if gates is None:
        warning(warnings, "'quality_gates' is missing. Add at least one quality gate.")
    elif not isinstance(gates, list):
        error(errors, "'quality_gates' must be an array.")
    else:
        gate_ids = set()
        for i, gate in enumerate(gates):
            if not isinstance(gate, dict):
                error(errors, f"quality_gates[{i}] must be an object.")
                continue
            gid = gate.get("id")
            if not gid:
                error(errors, f"quality_gates[{i}] is missing 'id'.")
            elif gid in gate_ids:
                error(errors, f"quality_gates: duplicate id '{gid}'.")
            else:
                gate_ids.add(gid)
            if not gate.get("label"):
                warning(warnings, f"quality_gates[{i}] ({gid}) is missing 'label'.")
            gate_type = gate.get("type")
            if gate_type is not None and gate_type not in VALID_GATE_TYPES:
                error(errors,
                      f"quality_gates[{i}] ({gid}) has unknown type '{gate_type}'. "
                      f"Accepted: {', '.join(sorted(VALID_GATE_TYPES))}.")
            severity = gate.get("severity")
            if severity is not None and severity not in VALID_GATE_SEVERITIES:
                error(errors,
                      f"quality_gates[{i}] ({gid}) has unknown severity '{severity}'. "
                      f"Accepted: {', '.join(sorted(VALID_GATE_SEVERITIES))}.")
            if gate_type is not None and not isinstance(gate.get("params", {}), dict):
                error(errors, f"quality_gates[{i}] ({gid}) field 'params' must be an object.")
            params = gate.get("params", {})
            if gate_type == "command_exit_zero" and isinstance(params, dict):
                cmd = params.get("cmd")
                if not isinstance(cmd, list) or not cmd or not all(isinstance(x, str) and x for x in cmd):
                    error(errors,
                          f"quality_gates[{i}] ({gid}) command_exit_zero requires "
                          "'params.cmd' as a non-empty string array.")
                timeout_sec = params.get("timeout_sec", 120)
                if not isinstance(timeout_sec, int) or timeout_sec <= 0:
                    error(errors,
                          f"quality_gates[{i}] ({gid}) command_exit_zero requires "
                          "positive integer 'params.timeout_sec'.")
                elif timeout_sec > MAX_GATE_TIMEOUT_SEC:
                    error(errors,
                          f"quality_gates[{i}] ({gid}) command_exit_zero timeout_sec "
                          f"must be <= {MAX_GATE_TIMEOUT_SEC}.")
            if gate_type is None:
                warning(warnings,
                        f"quality_gates[{i}] ({gid}) uses legacy descriptive format. "
                        "Consider adding 'type', 'severity', and 'params' for executable gates.")

    # language_constraints
    lc = doc.get("language_constraints")
    if lc is not None and not isinstance(lc, dict):
        error(errors, "'language_constraints' must be an object.")

    # workflow_id should match conventional slug format
    if workflow_id and not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", workflow_id):
        warning(warnings, f"'workflow_id' = '{workflow_id}' is not a kebab-case slug.")


# ---------------------------------------------------------------------------
# execution-plan.json
# ---------------------------------------------------------------------------

def validate_execution_plan(doc: dict, errors: list, warnings: list):
    require_string(doc, "workflow_id", errors, warnings)
    require_string(doc, "mission_file", errors, warnings)

    skills_in_order = require_list(doc, "skills_in_order", errors) or []
    artifacts_expected = require_list(doc, "artifacts_expected", errors) or []

    skills = known_skills()
    for skill in skills_in_order:
        if isinstance(skill, str) and skills and skill not in skills:
            warning(warnings, f"Skill '{skill}' (skills_in_order) does not exist in skills/.")

    for sentinel in ("quality-report.json", "run-manifest.json"):
        if sentinel not in artifacts_expected:
            warning(warnings, f"'artifacts_expected' does not include '{sentinel}'.")

    # quality_gates: accept list of objects or list of strings (both patterns exist)
    gates = doc.get("quality_gates")
    if gates is None:
        warning(warnings, "'quality_gates' is missing.")
    elif not isinstance(gates, list):
        error(errors, "'quality_gates' must be an array.")


# ---------------------------------------------------------------------------
# run-manifest.json
# ---------------------------------------------------------------------------

def validate_run_manifest(doc: dict, errors: list, warnings: list):
    run_id = require_string(doc, "run_id", errors, warnings)
    if run_id and not RUN_ID_PATTERN.match(run_id):
        warning(warnings,
                f"'run_id' = '{run_id}' does not match expected pattern "
                "RUN-<WORKFLOW>-<TIMESTAMP>[-<UUID>].")

    require_string(doc, "workflow_id", errors, warnings)

    require_list(doc, "skills_used", errors, allow_empty=True)
    require_list(doc, "artifacts_in", errors, allow_empty=True)
    require_list(doc, "artifacts_out", errors, allow_empty=True)
    require_list(doc, "quality_gates", errors, allow_empty=True)

    status = doc.get("status")
    if status is None:
        error(errors, "Required field 'status' is missing.")
    elif status not in VALID_STATUSES:
        error(errors,
              f"'status' = '{status}' is not valid. Accepted: {', '.join(sorted(VALID_STATUSES))}.")

    # If completed (not running), should have completed_at
    if status in VALID_COMPLETED_STATUSES and not doc.get("completed_at"):
        warning(warnings, f"Run has status '{status}' but 'completed_at' is missing.")

    # Warn on legacy status value
    if status == "good":
        error(errors, "'status' = 'good' is a legacy value. Use 'pass', 'review', or 'fail'.")


# ---------------------------------------------------------------------------
# quality-report.json
# ---------------------------------------------------------------------------

def validate_quality_report(doc: dict, errors: list, warnings: list):
    # 'artifact' is the canonical field name; 'example' is a legacy alias
    if not doc.get("artifact"):
        if doc.get("example"):
            warning(warnings,
                    "Field 'example' is a legacy alias for 'artifact'. "
                    "Rename it to 'artifact' for future compatibility.")
        else:
            error(errors, "Required field 'artifact' is missing or empty.")

    require_string(doc, "workflow_id", errors, warnings)

    checks = require_list(doc, "programmatic_checks", errors, allow_empty=True) or []
    for i, chk in enumerate(checks):
        if not isinstance(chk, dict):
            error(errors, f"programmatic_checks[{i}] must be an object.")
            continue
        if not chk.get("id"):
            error(errors, f"programmatic_checks[{i}] is missing 'id'.")
        chk_status = chk.get("status")
        if chk_status not in VALID_COMPLETED_STATUSES:
            error(errors,
                  f"programmatic_checks[{i}] 'status' = '{chk_status}' is not valid. "
                  f"Accepted: {', '.join(sorted(VALID_COMPLETED_STATUSES))}.")
        if not chk.get("note"):
            warning(warnings, f"programmatic_checks[{i}] ({chk.get('id', '?')}) is missing 'note'.")

    if not isinstance(doc.get("rubric_checks", []), list):
        error(errors, "'rubric_checks' must be an array.")
    if not isinstance(doc.get("llm_audit_checks", []), list):
        error(errors, "'llm_audit_checks' must be an array.")

    overall = doc.get("overall_status")
    if overall not in VALID_COMPLETED_STATUSES:
        error(errors,
              f"'overall_status' = '{overall!r}' is not valid. "
              f"Accepted: {', '.join(sorted(VALID_COMPLETED_STATUSES))}.")


# ---------------------------------------------------------------------------
# Type inference
# ---------------------------------------------------------------------------

TYPE_MAP = {
    "workflow-spec": validate_workflow_spec,
    "execution-plan": validate_execution_plan,
    "run-manifest": validate_run_manifest,
    "quality-report": validate_quality_report,
}

FILENAME_HINTS = {
    "workflow-spec.json": "workflow-spec",
    "execution-plan.json": "execution-plan",
    "run-manifest.json": "run-manifest",
    "quality-report.json": "quality-report",
}


def infer_type(path: Path) -> Optional[str]:
    return FILENAME_HINTS.get(path.name)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Validate workflow-spec, execution-plan, run-manifest, or quality-report JSON files."
    )
    parser.add_argument("--file", required=True, help="Path to the JSON file to validate")
    parser.add_argument(
        "--type",
        choices=list(TYPE_MAP.keys()),
        help="File type (inferred from filename if omitted)",
    )
    parser.add_argument("--output", help="Optional: write JSON report to this path")
    args = parser.parse_args()

    file_path = Path(args.file)
    errors: list = []
    warnings: list = []

    if not file_path.exists():
        error(errors, f"File not found: {file_path}")
        _emit(file_path, args.type or "unknown", errors, warnings, args.output)
        sys.exit(1)

    try:
        doc = json.loads(file_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        error(errors, f"Invalid JSON: {exc}")
        _emit(file_path, args.type or "unknown", errors, warnings, args.output)
        sys.exit(1)

    if not isinstance(doc, dict):
        error(errors, "File must contain a JSON object, not a list or scalar.")
        _emit(file_path, args.type or "unknown", errors, warnings, args.output)
        sys.exit(1)

    artifact_type = args.type or infer_type(file_path)
    if artifact_type is None:
        error(errors,
              f"Cannot infer file type from filename '{file_path.name}'. "
              f"Pass --type explicitly: {', '.join(TYPE_MAP.keys())}.")
        _emit(file_path, "unknown", errors, warnings, args.output)
        sys.exit(1)

    TYPE_MAP[artifact_type](doc, errors, warnings)
    _emit(file_path, artifact_type, errors, warnings, args.output)
    sys.exit(1 if errors else 0)


def _emit(file_path: Path, artifact_type: str, errors: list, warnings: list, output_path):
    report = {
        "file": str(file_path),
        "type": artifact_type,
        "errors": errors,
        "warnings": warnings,
        "overall_status": "fail" if errors else ("review" if warnings else "pass"),
    }

    if output_path:
        Path(output_path).write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    if errors:
        print(f"\n[FAIL] {file_path.name} ({artifact_type}) — "
              f"{len(errors)} error(s), {len(warnings)} warning(s)\n")
        for e in errors:
            print(f"  ERROR   {e['message']}")
        for w in warnings:
            print(f"  WARNING {w['message']}")
    elif warnings:
        print(f"\n[REVIEW] {file_path.name} ({artifact_type}) — "
              f"0 errors, {len(warnings)} warning(s)\n")
        for w in warnings:
            print(f"  WARNING {w['message']}")
    else:
        print(f"\n[PASS] {file_path.name} ({artifact_type}) — valid.\n")


if __name__ == "__main__":
    main()

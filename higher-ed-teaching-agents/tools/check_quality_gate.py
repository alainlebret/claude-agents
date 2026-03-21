#!/usr/bin/env python3
import argparse
import json
import re
import subprocess
from pathlib import Path

ALLOWED_TYPES = {
    "artifact_exists",
    "directory_nonempty",
    "json_field_equals",
    "threshold_max",
    "command_exit_zero",
    "manual_attestation",
}
ALLOWED_SEVERITIES = {"required", "warning"}
POST_CHECK_ARTIFACTS = {"quality-report.json", "run-manifest.json"}
MAX_TIMEOUT_SEC = 300

PATH_PATTERN = re.compile(r"\b[\w./-]+(?:\.json|\.md|/)\b")


def safe_join(base: Path, rel: str) -> tuple[Path | None, str | None]:
    full = (base / rel).resolve()
    try:
        full.relative_to(base)
    except ValueError:
        return None, f"{rel} (path traversal rejected)"
    return full, None


def validate_command_policy(cmd: list[str]) -> tuple[bool, str]:
    """
    Restrict command gates to a strict allowlist of deterministic toolchain
    invocations. This prevents arbitrary command execution from untrusted plans.
    """
    binary = cmd[0]
    # Disallow path-based executables such as ./tool or /usr/bin/tool
    if binary != Path(binary).name:
        return False, f"Executable must be a bare command name, got '{binary}'."

    if binary == "cmake":
        if len(cmd) >= 2 and cmd[1] == "--build":
            return True, ""
        if len(cmd) >= 2 and cmd[1] == "-S":
            return True, ""
        return False, "Only 'cmake -S ... -B ...' and 'cmake --build ...' are allowed."

    if binary == "ctest":
        if "--test-dir" in cmd:
            return True, ""
        return False, "ctest command must include '--test-dir'."

    if binary == "javac":
        if "-d" in cmd:
            return True, ""
        return False, "javac command must include '-d'."

    if binary == "java":
        if "-cp" in cmd:
            return True, ""
        return False, "java command must include '-cp'."

    if binary == "cargo":
        if len(cmd) >= 2 and cmd[1] in {"build", "test", "fmt", "clippy"}:
            return True, ""
        return False, "Only cargo build/test/fmt/clippy are allowed."

    return False, f"Command '{binary}' is not allowed in command_exit_zero gates."


def check_artifacts(example_dir: Path, expected: list[str]) -> tuple[bool, str]:
    missing = []
    for rel in expected:
        if rel in POST_CHECK_ARTIFACTS:
            continue
        full, err = safe_join(example_dir, rel)
        if err:
            missing.append(err)
            continue
        if full is not None and not full.exists():
            missing.append(rel)
    if missing:
        return False, f"Missing: {missing}"
    return True, "All expected deliverables present."


def get_field(obj, field_path: str):
    cur = obj
    for part in field_path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None, False
        cur = cur[part]
    return cur, True


def eval_typed_gate(example_dir: Path, gate: dict) -> tuple[str, str]:
    gate_type = gate.get("type")
    params = gate.get("params", {})
    if gate_type not in ALLOWED_TYPES:
        return "review", f"Unsupported gate type '{gate_type}'."
    if not isinstance(params, dict):
        return "review", "Gate params must be an object."

    if gate_type == "manual_attestation":
        return "review", "Manual attestation required."

    if gate_type == "artifact_exists":
        path = params.get("path")
        if not isinstance(path, str) or not path:
            return "review", "Missing params.path for artifact_exists."
        full, err = safe_join(example_dir, path)
        if err or full is None:
            return "fail", err or f"Path resolution failed for {path}."
        return ("pass", f"{path} exists.") if full.exists() else ("fail", f"{path} is missing.")

    if gate_type == "directory_nonempty":
        path = params.get("path")
        if not isinstance(path, str) or not path:
            return "review", "Missing params.path for directory_nonempty."
        full, err = safe_join(example_dir, path)
        if err or full is None:
            return "fail", err or f"Path resolution failed for {path}."
        if not full.exists():
            return "fail", f"{path} is missing."
        if not full.is_dir():
            return "fail", f"{path} exists but is not a directory."
        has_entries = any(True for _ in full.iterdir())
        return ("pass", f"{path} exists and is non-empty.") if has_entries else ("fail", f"{path} is empty.")

    if gate_type == "json_field_equals":
        path = params.get("path")
        field = params.get("field")
        expected = params.get("expected")
        if not isinstance(path, str) or not isinstance(field, str):
            return "review", "json_field_equals requires params.path and params.field."
        full, err = safe_join(example_dir, path)
        if err or full is None:
            return "fail", err or f"Path resolution failed for {path}."
        if not full.exists():
            return "fail", f"{path} is missing."
        try:
            doc = json.loads(full.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            return "fail", f"{path} is invalid JSON: {exc}"
        value, ok = get_field(doc, field)
        if not ok:
            return "fail", f"{path} missing field '{field}'."
        return ("pass", f"{path}:{field} matches expected value.") if value == expected else (
            "fail",
            f"{path}:{field} expected {expected!r}, got {value!r}.",
        )

    if gate_type == "threshold_max":
        path = params.get("path")
        field = params.get("field")
        max_value = params.get("max")
        if not isinstance(path, str) or not isinstance(field, str) or not isinstance(max_value, (int, float)):
            return "review", "threshold_max requires params.path, params.field, and numeric params.max."
        full, err = safe_join(example_dir, path)
        if err or full is None:
            return "fail", err or f"Path resolution failed for {path}."
        if not full.exists():
            return "fail", f"{path} is missing."
        try:
            doc = json.loads(full.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            return "fail", f"{path} is invalid JSON: {exc}"
        value, ok = get_field(doc, field)
        if not ok:
            return "fail", f"{path} missing field '{field}'."
        if not isinstance(value, (int, float)):
            return "fail", f"{path}:{field} is not numeric."
        return ("pass", f"{path}:{field}={value} <= {max_value}.") if value <= max_value else (
            "fail",
            f"{path}:{field}={value} exceeds max {max_value}.",
        )

    if gate_type == "command_exit_zero":
        cmd = params.get("cmd")
        cwd = params.get("cwd", ".")
        timeout_sec = params.get("timeout_sec", 120)
        if not isinstance(cmd, list) or not cmd or not all(isinstance(x, str) and x for x in cmd):
            return "review", "command_exit_zero requires params.cmd as a non-empty string array."
        allowed, reason = validate_command_policy(cmd)
        if not allowed:
            return "fail", f"Command policy violation: {reason}"
        if not isinstance(cwd, str) or not cwd:
            return "review", "command_exit_zero requires params.cwd as a non-empty string."
        if not isinstance(timeout_sec, int) or timeout_sec <= 0:
            return "review", "command_exit_zero requires positive integer params.timeout_sec."
        if timeout_sec > MAX_TIMEOUT_SEC:
            return "fail", f"command_exit_zero timeout_sec exceeds max allowed value ({MAX_TIMEOUT_SEC})."
        full_cwd, err = safe_join(example_dir, cwd)
        if err:
            return "fail", err
        if full_cwd is None or not full_cwd.exists():
            return "fail", f"Working directory '{cwd}' is missing."
        if not full_cwd.is_dir():
            return "fail", f"Working directory '{cwd}' is not a directory."
        try:
            result = subprocess.run(
                cmd,
                cwd=str(full_cwd),
                capture_output=True,
                text=True,
                timeout=timeout_sec,
                check=False,
            )
        except FileNotFoundError:
            return "fail", f"Command not found: {cmd[0]}"
        except subprocess.TimeoutExpired:
            return "fail", f"Command timed out after {timeout_sec}s: {' '.join(cmd)}"
        if result.returncode == 0:
            return "pass", f"Command succeeded: {' '.join(cmd)}"
        # Do not leak command output in reports; keep failure notes deterministic.
        return "fail", f"Command failed ({result.returncode}): {' '.join(cmd)} | output redacted"

    return "review", "Gate evaluation not implemented."


def infer_legacy_gate(example_dir: Path, gate: dict, expected: list[str]) -> tuple[str, str, str]:
    gate_id = gate.get("id", "unknown")
    label = str(gate.get("label", "")).lower()
    check = str(gate.get("check", ""))
    check_low = check.lower()

    if "expected-artifacts-present" in label:
        ok, note = check_artifacts(example_dir, expected)
        return "required", ("pass" if ok else "fail"), note

    paths = PATH_PATTERN.findall(check)
    if paths and ("exists" in check_low or "present" in check_low):
        missing = []
        for rel in paths:
            full, err = safe_join(example_dir, rel)
            if err:
                missing.append(err)
                continue
            if full is not None and not full.exists():
                missing.append(rel)
        if missing:
            return "required", "fail", f"Missing for {gate_id}: {missing}"
        return "required", "pass", f"All referenced files exist for {gate_id}."

    return "warning", "review", "Legacy descriptive gate requires manual attestation."


def main():
    parser = argparse.ArgumentParser(description="Check required workflow deliverables and quality gates.")
    parser.add_argument("--example", required=True, help="Example package directory")
    parser.add_argument("--execution-plan", required=True, help="Path to execution-plan.json")
    parser.add_argument("--output", required=True, help="Output quality-report.json")
    args = parser.parse_args()

    example_dir = Path(args.example).resolve()
    try:
        plan = json.loads(Path(args.execution_plan).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"File not found: {args.execution_plan}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {args.execution_plan}: {exc}")

    expected = plan.get("artifacts_expected", [])
    gates = plan.get("quality_gates", [])

    checks = []

    # Objective baseline gate that remains enforced even for legacy specs.
    artifacts_ok, artifacts_note = check_artifacts(example_dir, expected)
    checks.append({
        "id": "PC-ARTIFACTS",
        "severity": "required",
        "status": "pass" if artifacts_ok else "fail",
        "note": artifacts_note,
    })

    if not isinstance(gates, list):
        gates = []

    for gate in gates:
        if not isinstance(gate, dict):
            checks.append({
                "id": "unknown-gate",
                "severity": "warning",
                "status": "review",
                "note": "Invalid gate object in execution plan.",
            })
            continue

        gate_id = gate.get("id", "unknown-gate")
        gate_type = gate.get("type")
        severity = gate.get("severity")
        if severity not in ALLOWED_SEVERITIES:
            severity = None

        if gate_type:
            status, note = eval_typed_gate(example_dir, gate)
            if severity is None:
                severity = "warning" if gate_type == "manual_attestation" else "required"
        else:
            inferred_severity, status, note = infer_legacy_gate(example_dir, gate, expected)
            if severity is None:
                severity = inferred_severity

        checks.append({
            "id": gate_id,
            "severity": severity,
            "status": status,
            "note": note,
        })

    has_required_fail = any(c["severity"] == "required" and c["status"] == "fail" for c in checks)
    has_review = any(c["status"] == "review" for c in checks)
    overall_status = "fail" if has_required_fail else ("review" if has_review else "pass")

    report = {
        "artifact": str(example_dir.name),
        "workflow_id": plan.get("workflow_id", "unknown"),
        "programmatic_checks": checks,
        "rubric_checks": [],
        "llm_audit_checks": [],
        "overall_status": overall_status,
    }

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))

    if overall_status == "fail":
        raise SystemExit(1)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path
from datetime import datetime, timezone
import shutil
import subprocess
import uuid

def utcnow():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def git_commit(path: Path) -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(path), "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, check=False, timeout=5
        )
        return result.stdout.strip() if result.returncode == 0 else "unknown"
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return "unknown"

def ensure_json(path: Path, default):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps(default, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return default

def append_jsonl(path: Path, obj):
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")

def main():
    parser = argparse.ArgumentParser(description="Simulate a multi-agent workflow run into an isolated run directory.")
    parser.add_argument("--workflow", required=True)
    parser.add_argument("--example", required=True)
    parser.add_argument("--workflow-spec", required=True)
    parser.add_argument("--timeout", type=int, default=300, help="Timeout in seconds for subprocess calls")
    args = parser.parse_args()

    example_dir = Path(args.example).resolve()
    workflow_spec_path = Path(args.workflow_spec).resolve()
    try:
        workflow_spec = json.loads(workflow_spec_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"File not found: {workflow_spec_path}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {workflow_spec_path}: {exc}")

    if "workflow_id" not in workflow_spec:
        raise SystemExit(f"workflow-spec is missing required field 'workflow_id': {workflow_spec_path}")

    mission_path = example_dir / "mission.json"
    if not mission_path.exists():
        raise SystemExit(f"Missing mission.json in {example_dir}")

    run_id = f"RUN-{args.workflow.upper()}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:8]}"
    runs_root = example_dir / "runs"
    run_dir = runs_root / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    # Snapshot mission
    shutil.copy2(mission_path, run_dir / "mission.snapshot.json")

    # Initial manifest
    manifest = {
        "run_id": run_id,
        "workflow_id": workflow_spec["workflow_id"],
        "example_dir": str(example_dir),
        "created_at": utcnow(),
        "git_commit": git_commit(example_dir),
        "status": "running",
        "skills_used": workflow_spec.get("execution_order", []),
        "artifacts_in": workflow_spec.get("input_contract", []),
        "artifacts_out": [],
        "quality_gates": [],
    }
    (run_dir / "run-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Always generate execution plan from trusted workflow-spec. Do not reuse
    # potentially untrusted execution-plan.json from example directories.
    plan = {
        "workflow_id": workflow_spec["workflow_id"],
        "mission_file": "mission.snapshot.json",
        "skills_in_order": workflow_spec.get("execution_order", []),
        "artifacts_expected": workflow_spec.get("artifacts_expected", []),
        "quality_gates": workflow_spec.get("quality_gates", []),
    }
    (run_dir / "execution-plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    step_log = run_dir / "step-log.jsonl"
    # Truncate any pre-existing log so re-use of the directory never produces
    # a log with entries from multiple runs mixed together.
    step_log.write_text("", encoding="utf-8")

    for idx, skill in enumerate(plan.get("skills_in_order", []), start=1):
        append_jsonl(step_log, {
            "timestamp": utcnow(),
            "step_index": idx,
            "agent": skill,
            "action": "execute",
            "status": "done",
            "note": f"Simulated execution of skill `{skill}`."
        })

    # Evaluate quality gates through the shared gate engine.
    try:
        subprocess.run([
            sys.executable,
            str(Path(__file__).resolve().parents[1] / "tools" / "check_quality_gate.py"),
            "--example", str(example_dir),
            "--execution-plan", str(run_dir / "execution-plan.json"),
            "--output", str(run_dir / "quality-report.json"),
        ], check=True, timeout=args.timeout)
    except subprocess.TimeoutExpired:
        raise SystemExit(f"check_quality_gate.py timed out after {args.timeout}s.")
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"check_quality_gate.py exited with code {exc.returncode}.")
    quality = json.loads((run_dir / "quality-report.json").read_text(encoding="utf-8"))

    # finalize manifest
    manifest["quality_gates"] = plan.get("quality_gates", [])
    expected = plan.get("artifacts_expected", [])
    manifest["artifacts_out"] = [rel for rel in expected if (example_dir / rel).exists()]
    manifest["status"] = quality["overall_status"]  # pass | review | fail
    manifest["completed_at"] = utcnow()
    (run_dir / "run-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({
        "run_id": run_id,
        "run_dir": str(run_dir),
        "status": manifest["status"],
        "missing_artifacts": [
            c["note"] for c in quality.get("programmatic_checks", [])
            if c.get("id") == "PC-ARTIFACTS" and c.get("status") == "fail"
        ]
    }, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import argparse
import json
import sys
import uuid
from pathlib import Path
from datetime import datetime, timezone

def main():
    parser = argparse.ArgumentParser(description="Finalize or refresh run-manifest.json")
    parser.add_argument("--workflow-spec", required=True)
    parser.add_argument("--execution-plan", required=True)
    parser.add_argument("--example", required=True)
    parser.add_argument("--quality-report", help="Optional path to quality-report.json")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    try:
        workflow_spec = json.loads(Path(args.workflow_spec).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"File not found: {args.workflow_spec}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {args.workflow_spec}: {exc}")

    try:
        plan = json.loads(Path(args.execution_plan).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"File not found: {args.execution_plan}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {args.execution_plan}: {exc}")
    if "workflow_id" not in workflow_spec:
        raise SystemExit(f"workflow-spec is missing required field 'workflow_id': {args.workflow_spec}")

    example_dir = Path(args.example).resolve()

    artifacts_out = []
    for rel in workflow_spec.get("artifacts_expected", []):
        if (example_dir / rel).exists():
            artifacts_out.append(rel)

    status = "pass" if len(artifacts_out) == len(workflow_spec.get("artifacts_expected", [])) else "review"
    if args.quality_report:
        quality_path = Path(args.quality_report)
        if quality_path.exists():
            try:
                quality = json.loads(quality_path.read_text(encoding="utf-8"))
                quality_status = quality.get("overall_status")
                if quality_status in {"pass", "review", "fail"}:
                    status = quality_status
            except json.JSONDecodeError:
                print(
                    f"Warning: {args.quality_report} is invalid JSON — using artifact-presence fallback status.",
                    file=sys.stderr,
                )

    manifest = {
        "run_id": f"RUN-{workflow_spec['workflow_id'].upper()}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:8]}",
        "workflow_id": workflow_spec["workflow_id"],
        "skills_used": workflow_spec.get("execution_order", []),
        "artifacts_in": workflow_spec.get("input_contract", []),
        "artifacts_out": artifacts_out,
        "quality_gates": plan.get("quality_gates", []),
        "status": status,
        "completed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    Path(args.output).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.output}")

if __name__ == "__main__":
    main()

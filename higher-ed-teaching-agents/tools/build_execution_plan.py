#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description="Build execution-plan.json from a workflow spec and mission.")
    parser.add_argument("--workflow-spec", required=True, help="Path to workflow-spec.json")
    parser.add_argument("--mission", required=True, help="Path to mission.json")
    parser.add_argument("--output", required=True, help="Output execution-plan.json")
    args = parser.parse_args()

    try:
        workflow_spec = json.loads(Path(args.workflow_spec).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"File not found: {args.workflow_spec}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {args.workflow_spec}: {exc}")

    try:
        mission = json.loads(Path(args.mission).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"File not found: {args.mission}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {args.mission}: {exc}")

    if "workflow_id" not in workflow_spec:
        raise SystemExit(f"workflow-spec is missing required field 'workflow_id': {args.workflow_spec}")

    plan = {
        "workflow_id": workflow_spec["workflow_id"],
        "mission_title": mission.get("title", "untitled mission"),
        "mission_file": str(Path(args.mission).name),
        "skills_in_order": workflow_spec.get("execution_order", []),
        "artifacts_expected": workflow_spec.get("artifacts_expected", []),
        "quality_gates": workflow_spec.get("quality_gates", []),
        "human_review_required_if": workflow_spec.get("human_review_required_if", []),
    }

    Path(args.output).write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.output}")

if __name__ == "__main__":
    main()

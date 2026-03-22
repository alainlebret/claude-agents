#!/usr/bin/env python3
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser(description="Run a local orchestration scaffold for an example workflow.")
    parser.add_argument("--workflow", help="Workflow directory name")
    parser.add_argument("--request", help="Instructor request text; when provided, workflow is auto-routed before plan/build.")
    parser.add_argument("--request-file", help="Path to a text file containing the request (alternative to --request).")
    parser.add_argument("--workflows-root", default=str(ROOT / "workflows"), help="Directory containing workflow specs for routing")
    parser.add_argument("--routing-output", help="Optional output path for routing-decision.json (default: <example>/routing-decision.json)")
    parser.add_argument("--example", required=True, help="Example directory path")
    parser.add_argument("--simulate-run-dir", action="store_true", help="Also create an isolated run directory with logs and final report")
    parser.add_argument("--timeout", type=int, default=300, help="Timeout in seconds for each tool invocation (default: 300)")
    args = parser.parse_args()

    def run(cmd):
        print("$", " ".join(str(x) for x in cmd))
        try:
            subprocess.run(cmd, check=True, timeout=args.timeout)
        except subprocess.TimeoutExpired:
            raise SystemExit(f"Command timed out after {args.timeout}s: {' '.join(str(x) for x in cmd)}")
        except subprocess.CalledProcessError as exc:
            raise SystemExit(f"Command exited with code {exc.returncode}: {' '.join(str(x) for x in cmd)}")

    if args.request and args.request_file:
        raise SystemExit("Use either --request or --request-file, not both.")
    if not any([args.workflow, args.request, args.request_file]):
        raise SystemExit("Provide --workflow or provide --request/--request-file for automatic routing.")

    example_dir = Path(args.example).resolve()
    mission = example_dir / "mission.json"
    if not mission.exists():
        raise SystemExit(f"Missing mission.json in {example_dir}")

    workflows_root = Path(args.workflows_root).resolve()
    selected_workflow = args.workflow
    routing_output = Path(args.routing_output).resolve() if args.routing_output else (example_dir / "routing-decision.json")
    if args.request or args.request_file:
        route_cmd = [
            sys.executable, str(ROOT / "tools" / "route_workflow.py"),
            "--workflows-root", str(workflows_root),
            "--output", str(routing_output),
            "--workdir", str(example_dir),
        ]
        if mission.exists():
            route_cmd += ["--mission", str(mission)]
        if args.request:
            route_cmd += ["--request", args.request]
        else:
            route_cmd += ["--request-file", args.request_file]
        run(route_cmd)
        try:
            decision = json.loads(routing_output.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            raise SystemExit(f"Routing output missing or invalid: {routing_output}")

        selected_workflow = decision.get("selected_workflow")
        if not selected_workflow:
            raise SystemExit("Routing decision has no selected_workflow.")

    workflow_spec = workflows_root / selected_workflow / "workflow-spec.json"
    if not workflow_spec.exists():
        raise SystemExit(f"Missing workflow spec: {workflow_spec}")

    # Pre-flight: validate mission.json structure and semantics
    run([
        sys.executable, str(ROOT / "tools" / "validate_mission.py"),
        "--mission", str(mission),
    ])

    # Pre-flight: validate workflow-spec.json schema and skill references
    run([
        sys.executable, str(ROOT / "tools" / "validate_artifact.py"),
        "--file", str(workflow_spec),
        "--type", "workflow-spec",
    ])

    execution_plan = example_dir / "execution-plan.json"
    run_manifest = example_dir / "run-manifest.json"
    quality_report = example_dir / "quality-report.json"
    language_report = example_dir / "language-report.json"

    run([
        sys.executable, str(ROOT / "tools" / "build_execution_plan.py"),
        "--workflow-spec", str(workflow_spec),
        "--mission", str(mission),
        "--output", str(execution_plan),
    ])

    run([
        sys.executable, str(ROOT / "tools" / "check_quality_gate.py"),
        "--example", str(example_dir),
        "--execution-plan", str(execution_plan),
        "--output", str(quality_report),
    ])

    run([
        sys.executable, str(ROOT / "tools" / "check_language_policy.py"),
        "--example", str(example_dir),
        "--mission", str(mission),
        "--output", str(language_report),
    ])

    run([
        sys.executable, str(ROOT / "tools" / "finalize_run.py"),
        "--workflow-spec", str(workflow_spec),
        "--execution-plan", str(execution_plan),
        "--example", str(example_dir),
        "--quality-report", str(quality_report),
        "--output", str(run_manifest),
    ])

    if args.simulate_run_dir:
        run([
            sys.executable, str(ROOT / "tools" / "simulate_multi_agent_run.py"),
            "--workflow", selected_workflow,
            "--example", str(example_dir),
            "--workflow-spec", str(workflow_spec),
        ])
        runs_root = example_dir / "runs"
        run_entries = sorted(runs_root.iterdir()) if runs_root.exists() else []
        if not run_entries:
            raise SystemExit(f"No run directories found in {runs_root}")
        latest = run_entries[-1]
        # copy language report into run directory (only if it was produced)
        if language_report.exists():
            shutil.copy2(language_report, latest / "language-report.json")
        run([
            sys.executable, str(ROOT / "tools" / "render_final_report.py"),
            "--run-dir", str(latest),
        ])

    print("\nWorkflow scaffold completed.")
    print(f"- selected workflow: {selected_workflow}")
    if args.request or args.request_file:
        print(f"- routing decision: {routing_output}")
    print(f"- execution plan : {execution_plan}")
    print(f"- run manifest   : {run_manifest}")
    print(f"- quality report : {quality_report}")
    print(f"- language report: {language_report}")

    try:
        quality = json.loads(quality_report.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        raise SystemExit("Quality report missing or invalid after workflow run.")
    if quality.get("overall_status") == "fail":
        raise SystemExit("Workflow failed quality gates (overall_status=fail).")

    try:
        language = json.loads(language_report.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        raise SystemExit("Language report missing or invalid after workflow run.")
    if language.get("overall_status") == "fail":
        raise SystemExit("Workflow failed language policy checks (overall_status=fail).")

if __name__ == "__main__":
    main()

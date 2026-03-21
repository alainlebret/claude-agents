#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"File not found: {path}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {path}: {exc}")

def main():
    parser = argparse.ArgumentParser(description="Render a final markdown report from a run directory.")
    parser.add_argument("--run-dir", required=True)
    args = parser.parse_args()

    run_dir = Path(args.run_dir).resolve()
    if not run_dir.is_dir():
        raise SystemExit(f"Run directory not found: {run_dir}")

    manifest = load_json(run_dir / "run-manifest.json")
    quality = load_json(run_dir / "quality-report.json")
    plan = load_json(run_dir / "execution-plan.json")
    lang = None
    if (run_dir / "language-report.json").exists():
        lang = load_json(run_dir / "language-report.json")

    # Guard required manifest fields before any access
    for field in ("run_id", "workflow_id", "status"):
        if field not in manifest:
            raise SystemExit(f"run-manifest.json is missing required field '{field}'")

    lines = []
    lines.append(f"# Run report — {manifest['run_id']}")
    lines.append("")
    lines.append("## Summary")
    lines.append(f"- Workflow: `{manifest['workflow_id']}`")
    lines.append(f"- Status: `{manifest['status']}`")
    lines.append(f"- Created at: `{manifest.get('created_at', 'unknown')}`")
    lines.append(f"- Completed at: `{manifest.get('completed_at', 'unknown')}`")
    lines.append("")
    lines.append("## Skills executed")
    for skill in manifest.get("skills_used", []):
        lines.append(f"- `{skill}`")
    lines.append("")
    lines.append("## Expected deliverables")
    for art in plan.get("artifacts_expected", []):
        marker = "present" if art in manifest.get("artifacts_out", []) else "missing"
        lines.append(f"- `{art}` — {marker}")
    lines.append("")
    lines.append("## Quality checks")
    for chk in quality.get("programmatic_checks", []):
        lines.append(f"- `{chk['id']}` — `{chk['status']}` — {chk['note']}")
    if lang is not None:
        lines.append("")
        lines.append("## Language checks")
        lines.append(f"- Overall language status: `{lang.get('overall_status', 'unknown')}`")
        for chk in lang.get("checks", []):
            lines.append(f"- `{chk['artifact']}` — expected `{chk['expected_language']}`, detected `{chk['detected_language']}` — `{chk['status']}`")
    lines.append("")
    lines.append("## Conclusion")
    statuses = [quality.get("overall_status")]
    if lang is not None:
        statuses.append(lang.get("overall_status"))
    if all(s == "pass" for s in statuses):
        lines.append("This simulated run passed the current quality and language gate set.")
    else:
        lines.append("This simulated run requires review before being treated as validated.")
    lines.append("")
    out = run_dir / "final-report.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out}")

if __name__ == "__main__":
    main()

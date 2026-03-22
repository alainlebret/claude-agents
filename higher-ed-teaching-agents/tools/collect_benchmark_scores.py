#!/usr/bin/env python3
"""collect_benchmark_scores.py — aggregate real grading run scores into benchmark-report.json.

Usage:
    python3 tools/collect_benchmark_scores.py \\
        --benchmark-case examples/python-tp-correction/benchmark-case.json \\
        --scores-dir    examples/python-tp-correction/benchmark/scores \\
        --output        examples/python-tp-correction/benchmark/benchmark-report.json

Each file in --scores-dir must be a JSON object mapping student_id -> score (int):
    { "student-01": 18, "student-02": 11, "student-03": 6 }

One file per grading run, named run-1.json, run-2.json, … (any name is fine).
The tool computes max score delta and ranking inversions across all runs,
then writes benchmark-report.json.
"""

import argparse
import json
import sys
from pathlib import Path


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read {path}: {exc}", file=sys.stderr)
        sys.exit(1)


def ranking(scores: dict[str, int]) -> list[str]:
    """Return student IDs sorted by descending score (ties broken by ID)."""
    return [sid for sid, _ in sorted(scores.items(), key=lambda x: (-x[1], x[0]))]


def main() -> None:
    parser = argparse.ArgumentParser(description="Aggregate grading run scores into benchmark-report.json")
    parser.add_argument("--benchmark-case", required=True, type=Path)
    parser.add_argument("--scores-dir", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    case = load_json(args.benchmark_case)
    delta_threshold = case.get("score_delta_threshold", 2)
    inversion_threshold = case.get("ranking_inversions_threshold", 0)

    score_files = sorted(args.scores_dir.glob("*.json"))
    if not score_files:
        print(f"ERROR: no .json files found in {args.scores_dir}", file=sys.stderr)
        sys.exit(1)

    runs: list[dict[str, int]] = []
    for f in score_files:
        data = load_json(f)
        if not isinstance(data, dict):
            print(f"ERROR: {f} must be a JSON object", file=sys.stderr)
            sys.exit(1)
        runs.append({k: int(v) for k, v in data.items()})

    # Reference = first run
    reference = runs[0]
    all_students = list(reference.keys())
    base_ranking = ranking(reference)

    max_delta = 0
    ranking_inversions = 0
    per_run_details = []

    for i, run in enumerate(runs):
        run_delta = max(abs(run.get(sid, 0) - reference[sid]) for sid in all_students)
        run_ranking = ranking(run)
        inversion = run_ranking != base_ranking

        per_run_details.append({
            "run": i + 1,
            "scores": run,
            "ranking": run_ranking,
            "max_delta_vs_reference": run_delta,
            "ranking_differs": inversion,
        })

        max_delta = max(max_delta, run_delta)
        if inversion:
            ranking_inversions += 1

    delta_ok = max_delta <= delta_threshold
    inversion_ok = ranking_inversions <= inversion_threshold

    if delta_ok and inversion_ok:
        status = "pass"
    elif not delta_ok and not inversion_ok:
        status = "fail"
    else:
        status = "review"

    report = {
        "benchmark": case.get("case_id", "unknown"),
        "workflow": case.get("workflow", "unknown"),
        "runs_checked": len(runs),
        "reference_scores": reference,
        "reference_ranking": base_ranking,
        "max_score_delta": max_delta,
        "score_delta_threshold": delta_threshold,
        "ranking_inversions": ranking_inversions,
        "ranking_inversions_threshold": inversion_threshold,
        "per_run": per_run_details,
        "status": status,
        "interpretation": (
            "All runs within thresholds — grading is stable."
            if status == "pass"
            else "Score delta or ranking inversion exceeded threshold — human review required."
            if status == "fail"
            else "One threshold exceeded — partial instability detected."
        ),
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"benchmark-report.json written to {args.output}")
    print(f"  Status        : {status.upper()}")
    print(f"  Runs checked  : {len(runs)}")
    print(f"  Max delta     : {max_delta} (threshold: {delta_threshold})")
    print(f"  Inversions    : {ranking_inversions} (threshold: {inversion_threshold})")


if __name__ == "__main__":
    main()

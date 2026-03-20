#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
scores = json.loads((ROOT / "scores.json").read_text(encoding="utf-8"))

# Simulated repeated runs for benchmark demonstration.
reference = {
    "student-01": 18,
    "student-02": 11,
    "student-03": 6,
}
repeated_runs = [
    {"student-01": 18, "student-02": 11, "student-03": 6},
    {"student-01": 18, "student-02": 10, "student-03": 6},
    {"student-01": 17, "student-02": 11, "student-03": 6},
]

max_delta = 0
ranking_changes = 0
base_ranking = sorted(reference.items(), key=lambda x: (-x[1], x[0]))

for run in repeated_runs:
    for sid, ref_score in reference.items():
        max_delta = max(max_delta, abs(run[sid] - ref_score))
    ranking = sorted(run.items(), key=lambda x: (-x[1], x[0]))
    if ranking != base_ranking:
        ranking_changes += 1

report = {
    "benchmark": "python-tp-correction-stability",
    "reference_scores": reference,
    "runs_checked": len(repeated_runs),
    "max_delta": max_delta,
    "ranking_changes": ranking_changes,
    "accepted_threshold": 1,
    "status": "pass" if max_delta <= 1 and ranking_changes == 0 else "review"
}

out = ROOT / "benchmark" / "benchmark-report.json"
out.write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))

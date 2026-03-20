# Benchmark Correction Stability

1. Load fixed evidence-based grading case.
2. Re-run grading or simulated score computation several times.
3. Measure score delta and ranking delta.
4. Emit `benchmark-report.json`.
5. Fail if thresholds are exceeded.

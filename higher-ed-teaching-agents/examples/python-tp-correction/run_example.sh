#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
python3 "$ROOT/tools/run_workflow.py"   --workflow python-tp-correction-end-to-end   --example "$(cd "$(dirname "$0")" && pwd)"   --simulate-run-dir

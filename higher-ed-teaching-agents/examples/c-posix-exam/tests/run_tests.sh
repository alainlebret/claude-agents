#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
REF="$ROOT/reference"
TMP="$ROOT/tests/tmp"
mkdir -p "$TMP"
cd "$REF"

echo "[T1] build"
make clean >/dev/null 2>&1 || true
make

echo "[T2] nominal execution"
./supervisor "$TMP/nominal.log" /bin/echo hello
grep -Eq '^[0-9]+ hello$' "$TMP/nominal.log"

echo "[T3] exit status propagation"
set +e
./supervisor "$TMP/status.log" /bin/sh -c 'exit 7'
status=$?
set -e
test "$status" -eq 7

echo "[T4] logfile open failure"
set +e
./supervisor /this/path/does/not/exist/log.txt /bin/echo hello >/dev/null 2>&1
status=$?
set -e
test "$status" -eq 3

echo "[T5] missing command failure"
set +e
./supervisor "$TMP/missing.log" /definitely_missing_command >/dev/null 2>&1
status=$?
set -e
test "$status" -eq 127

echo "All C/POSIX example tests passed."

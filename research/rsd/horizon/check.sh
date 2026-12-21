#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
python3 -B ../tc/manifest.py
python3 -B manifest.py
for script in learning/check recovery/check memory/check speculation/check cascade/check \
    diamond/probe diamond/check shadows/probe targets/probe returns/check \
    load/score recent/evaluate timeliness/check bypass/check overrides/check \
    overrides/durations teacher/check teacher/ports teacher/queue_test cost/check cost/cap cost/feedback cost/equal/check steering/check; do
    echo "Checking $script"
    python3 -B "$script.py"
done
python3 -B cost/check.py --execute
python3 -B reconcile.py
python3 -B sensitivity.py
tmp=$(mktemp -d)
trap 'rm -f "$tmp/route-test"; rmdir "$tmp"' EXIT
c++ -std=c++17 -O2 -Wall -Werror steering/test.cc -o "$tmp/route-test"
MODE=5 SKIP=0 "$tmp/route-test"
echo "All offline horizon checks passed."

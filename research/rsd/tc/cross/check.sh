#!/bin/bash
# Run offline, from either the research worktree or its clean export.
set -euo pipefail
cd "$(dirname "$0")"
python3 -B apps/qa.py
python3 -B audit/transitions.py | cmp - audit/transitions.csv
python3 -B bound/check.py
python3 -B cycles/verify.py | cmp - cycles/witness.csv
(cd maskcheck && python3 -B check.py | cmp - summary.csv)
(cd layout && python3 -B audit.py)
python3 -B probe/score.py
python3 -B measure.py guard verify
python3 -B first/analyze.py
python3 -B first/trace.py | cmp - first/trace.csv
python3 -B measure.py window verify
python3 -B external/verify.py
python3 -B external/timing.py
python3 -B votes/read.py
python3 -B review/check.py
python3 -B inverse/check.py
python3 -B route/read.py
python3 -B robust/check.py
python3 -B wires/check.py
python3 -B collision/read.py
python3 -B timing.py | cmp - timing.csv
python3 -B ledger.py | cmp - ledger.csv
python3 -B viewer.py | cmp - results.html

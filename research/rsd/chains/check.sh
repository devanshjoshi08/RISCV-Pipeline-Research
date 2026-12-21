#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
python3 -B ../tc/manifest.py
python3 -B ../horizon/manifest.py
python3 -B manifest.py
for group in pilot reserved pilot2 reserved2; do
    python3 -B verify.py "$group"
done
for check in inputs/extract audit/check scheduler/check equal/check rv/check transfer/verify \
             launch/check address_audit/verify waiting/check mask/check ports/check ports/audit/verify modern/check modern/timing \
             modern/strata modern/sensitivity modern/audit/verify modern/audit/physical/verify replay/check records/check records/performance; do
    echo "Checking $check"
    (cd "$(dirname "$check")"; python3 -B "$(basename "$check").py")
done
echo "All offline chain checks passed."

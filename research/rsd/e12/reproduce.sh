#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
suite=$1
extra=$2
work=$(mktemp -d "${TMPDIR:-/tmp}/rsd-e12.XXXXXXXX")
echo "Build, simulations and logs will remain in $work"
export JOBS=${JOBS:-2}
"${UNICORN_PYTHON:-python3}" -B count_reference.py "$suite" > "$work/branch_reference.csv"
"${UNICORN_PYTHON:-python3}" -B count_reference.py "$extra" --holdout > "$work/branch_holdout.csv"
cmp branch_reference.csv "$work/branch_reference.csv"
cmp branch_holdout.csv "$work/branch_holdout.csv"
bash build.sh "$work/src"
python3 -B run.py "$work/src" "$suite" "$work/data"
python3 -B run.py "$work/src" "$extra" "$work/held" --holdout
cmp summary.csv "$work/data/summary.csv"
cmp holdout.csv "$work/held/summary.csv"
python3 -B analyze.py "$work/data/summary.csv" | cmp - analysis.txt
python3 -B holdout.py "$work/held/summary.csv" | cmp - held-results.txt
echo 'E12 reproduced.'

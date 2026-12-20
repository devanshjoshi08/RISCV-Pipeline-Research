#!/bin/sh
# Give the stock Processor directory, built E23 checkout root and a fresh scratch path.
set -eu
cd "$(dirname "$0")"
proc=${1:?supply absolute path of stock Processor}
core=${2:?supply absolute path of built E23 checkout}
work=${3:?supply absolute scratch path}
py=${PYTHON:-python3}
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$work"
"$py" -B prepare.py "$proc" "$work/batch" >"$work/build.log" 2>&1
"$py" -B ../e22/run.py "$core" "$work/runs" "$work/batch" "$work/batch" "$work/batch" \
    --cohort extra --grid ct30,ct31 --jobs 2 >"$work/runs.log" 2>&1
"$py" -B score.py "$work"
"$py" -B archive.py "$work/runs" "$work/rtl-logs.tar.xz"
for file in attempts.csv branches.csv manifest.csv reference.csv; do
    cmp "$file" "$work/batch/$file"
done
cmp summary.csv "$work/runs/summary.csv"
cmp pairs.csv "$work/pairs.csv"
cmp aggregate.csv "$work/aggregate.csv"
echo "All eight alternate images and sixteen E23 runs matched."

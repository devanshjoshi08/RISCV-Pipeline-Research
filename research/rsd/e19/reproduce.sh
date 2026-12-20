#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
old=$1
extra=$2
layouts=$3
w=$(mktemp -d "${TMPDIR:-/tmp}/diagnostics.XXXXXXXX")
echo "$w"
"${UNICORN_PYTHON:-python3}" -B e18/trace.py "$w/trace0" "$old" e12/branch_reference.csv "$extra" e12/branch_holdout.csv | cmp - e18/trace0.log
for pad in 4 64 256; do
    "${UNICORN_PYTHON:-python3}" -B e18/trace.py "$w/trace$pad" "$layouts/old$pad" "$layouts/old$pad/branches.csv" "$layouts/ext$pad" "$layouts/ext$pad/branches.csv" | cmp - "e18/trace$pad.log"
done
c++ -O3 -std=c++17 e18/collision.cpp -o "$w/check"
"$w/check" "$w/trace0"/*.br |cmp - e18/collision.csv
bash e18/build.sh "$w/probe"
python3 -B e18/observe.py "$w/probe" "$old" "$extra" "$w/observations"
python3 -B e18/analyze.py "$w/observations" "$w/trace0" "$w/diagnosis"
for file in sites programs; do cmp "e18/$file.csv" "$w/diagnosis/$file.csv"; done
bash e19/build.sh "$w/monitor"
for mode in hybrid global; do
    python3 -B e19/observe.py "$w/monitor" "$old" "$extra" "$w/$mode" "$mode"
done
python3 -B e19/paths.py "$w/pair" "$w"
for file in streams differences; do cmp "e19/$file.csv" "$w/pair/$file.csv"; done

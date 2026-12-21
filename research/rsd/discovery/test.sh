#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
dest=$(mktemp -d "${TMPDIR:-/tmp}/dtest.XXXXXXXX")
trap 'rm -rf "$dest"' EXIT
for file in compact/test compact/loop_test baselines/test e23/test audit/e25_order; do
    c++ -O3 -std=c++17 -Icompact "$file.cpp" -o "$dest/model"
    "$dest/model" > "$dest/report"
    if [[ $file == e23/test ]]; then cmp e23/test.log "$dest/report"; else tail -1 "$dest/report"; fi
done
bash e24/test.sh "$dest/table" > "$dest/table.log"
tail -1 "$dest/table.log" |cmp - e24/test.txt
echo 'Dual-lookup table and reference model match.'
bash proof/run.sh

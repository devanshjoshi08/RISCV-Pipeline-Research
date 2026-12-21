#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
out=$1
mkdir "$out"
EXTRA_PATCH="$PWD/quant/patch.py" bash core/build.sh "$out/ordinary"
EXTRA_PATCH="$PWD/quant/with_loop.py" bash core/build.sh "$out/loops"
for suite in new9 data old45; do
    case "$suite" in new9) b=$3;;data) b=$4;;old45) b=$2;;esac
    python3 -B core/grid.py "$out/ordinary" "$b" "$out/${suite}_grid" --new-inputs --quant --jobs 6 >"$out/${suite}_grid.log"
    python3 -B core/grid.py "$out/loops" "$b" "$out/${suite}_guard" --new-inputs --quant --loop --jobs 6 >"$out/${suite}_guard.log"
done

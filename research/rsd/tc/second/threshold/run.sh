#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
out=$1
mkdir "$out"
EXTRA_PATCH="$PWD/threshold/loop.py" bash core/build.sh "$out/loops"
EXTRA_PATCH="$PWD/threshold/patch.py" bash core/build.sh "$out/ordinary"
for suite in confirmation new9 old45; do
    case "$suite" in new9) b=$3;;confirmation) b=$4;;old45) b=$2;;esac
    python3 -B core/grid.py "$out/loops" "$b" "$out/${suite}_guard" --new-inputs --threshold --loop --jobs 5 >"$out/${suite}_guard.log"
    python3 -B core/grid.py "$out/ordinary" "$b" "$out/${suite}_grid" --new-inputs --threshold --jobs 5 >"$out/${suite}_grid.log"
done

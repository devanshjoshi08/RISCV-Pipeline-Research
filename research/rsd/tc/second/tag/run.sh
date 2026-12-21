#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
out=$1
mkdir "$out"
EXTRA_PATCH="$PWD/tag/patch.py" bash core/build.sh "$out/loops"
for suite in confirmation new9 old45;do
    case "$suite" in new9) b=$3;;confirmation) b=$4;;old45) b=$2;;esac
    python3 -B core/grid.py "$out/loops" "$b" "$out/$suite" --new-inputs --pairtag --jobs 2 >"$out/$suite.log"
done

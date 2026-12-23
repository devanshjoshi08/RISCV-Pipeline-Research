#!/bin/sh
set -eu
cd "$(dirname "$0")"
export SP_ENGINE=1 WA_CACHE=2
make .build/helper .build/helpermem .build/cause .build/witness .build/affine
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
for what in helper helpermem cause witness; do
    python3 -B "run$what.py" 1800000 600000 > "$out/$what.wa2.csv"
    cmp "$out/$what.wa2.csv" "data/$what.wa2.csv"
    python3 -B "roll$what.py" "$out/$what.wa2.csv"
done
python3 -B runaffine.py 1800000 600000 first_int first_compress first_web fresh_web v2:708 v2:710 v2:723 v2:727 v2:734 v2:735 v2:753 phase2:708 phase2:710 phase2:727 phase2:735 > "$out/affine.focus.csv"
cmp "$out/affine.focus.csv" data/affine.focus.csv
python3 -B rollaffine.py "$out/affine.focus.csv"
make .build/split
python3 -B runsplit.py 1800000 600000 > "$out/split.wa2.csv"
cmp "$out/split.wa2.csv" data/split.wa2.csv
python3 -B rollsplit.py "$out/split.wa2.csv"

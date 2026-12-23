#!/bin/sh
set -eu
cd "$(dirname "$0")"
make .build/v2skew .build/v2adapt .build/v2banktime
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
python3 -B runskew.py 9 --verify > "$out/skew.cross9.csv"
cmp "$out/skew.cross9.csv" data/skew.cross9.csv
grep -v disjoint "$out/skew.cross9.csv" | cmp - data/skew.9.csv
python3 -B runadapt.py 9 > "$out/adapt.9.csv"
cmp "$out/adapt.9.csv" data/adapt.9.csv
python3 -B rolladapt.py data/adapt.9.csv
python3 -B rollskew.py data/skew.9.csv data/skew.cross9.csv
python3 -B runtime.py 3 3 1 12 1 0 1234567 > "$out/time.base.csv"
python3 -B runtime.py 3 3 4 24 1 0 1234567 > "$out/time.replay.csv"
python3 -B runtime.py 3 6 1 12 1 0 1234567 > "$out/time.look.csv"
for s in base replay look; do cmp "$out/time.$s.csv" "data/time.$s.csv"; done
python3 -B rolltime.py data/time.*.csv

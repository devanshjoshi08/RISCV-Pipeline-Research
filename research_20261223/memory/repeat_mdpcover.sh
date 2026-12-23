#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset KEEP_MISC READ_WRITE SITES
export SP_ENGINE=1 WA_CACHE=2
make .build/mdpcover .build/release .build/budget
out=$(mktemp -d .build/mdpreplay.XXXXXX)
trap 'rm -rf "$out"' EXIT
python3 -B runmdpcover.py 1800000 600000 > "$out/mdpcover.v2.csv"
KEEP_MISC=1 python3 -B runmdpcover.py 1800000 600000 phase2:777 > "$out/mdpcover.zstd.opaque.csv"
python3 -B runrelease.py 1800000 600000 phase2:777 > "$out/release.zstd.csv"
SITES=1 python3 -B runrelease.py 1800000 600000 phase2:777 | tail -n +2 > "$out/release.sites.csv"
READ_WRITE=1 python3 -B runrelease.py 1800000 600000 > "$out/release.rmw.csv"
sed -n '1p;/777\.zstd_r\.sp1/p' "$out/release.rmw.csv" > "$out/release.rmw.zstd.csv"
python3 -B runbudget.py 1800000 600000 "$out/budget.v2.csv.gz"
for file in "$out"/*; do cmp "$file" "data/$(basename "$file")"; done
python3 -B rollmdpcover.py data/mdpcover.v2.csv
python3 -B rollrelease.py data/release.rmw.csv
python3 -B rollbudget.py "$out/budget.v2.csv.gz"

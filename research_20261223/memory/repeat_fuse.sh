#!/bin/sh
set -eu
cd "$(dirname "$0")"
export SP_ENGINE=1 WA_CACHE=2
make .build/fuse .build/restrict
out=$(mktemp -d .build/fusereplay.XXXXXX)
trap 'rm -rf "$out"' EXIT
for item in fuse restrict; do
    python3 -B "run$item.py" 1800000 600000 > "$out/$item.v2.csv"
    cmp "$out/$item.v2.csv" "data/$item.v2.csv"
    python3 -B "roll$item.py" "$out/$item.v2.csv"
done

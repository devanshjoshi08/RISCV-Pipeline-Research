#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=${1:-.build/check}
mkdir -p "$out"
make .build/census .build/dag .build/v2haz .build/v2count
python3 -B run.py --verify 512 114 192 400000 2400000 > "$out/census.first.csv"
for setup in 0 1 5 7; do
    m=0x20ff
    if [ "$setup" -eq 5 ]; then m=0x3fff; fi
    python3 -B run.py --exe dag 400000 2400000 "$setup" "$m" > "$out/dag.first.$setup.csv"
done
python3 -B v2.py --verify v2count > "$out/v2count.csv"
python3 -B v2.py v2haz 400000 2000000 0xC0 7 > "$out/v2haz.csv"
for f in census.first.csv dag.first.0.csv dag.first.1.csv dag.first.5.csv dag.first.7.csv v2count.csv v2haz.csv; do
   cmp "$out/$f" "data/$f"
done

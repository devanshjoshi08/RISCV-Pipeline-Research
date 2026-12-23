#!/bin/sh
set -eu
for h in 8 9; do
  for k in 0 50; do
    sh metal.sh overlap_law.py "$h" "$k" > "overlap_${h}_${k}.csv"
  done
done
python3 -B overlap_sum.py > overlap_delta.csv

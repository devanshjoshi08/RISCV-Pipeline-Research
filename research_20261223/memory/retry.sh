#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=${1:-.build/shared}
mkdir -p "$out"
make .build/v2shared
cases='10/8/4/32/4,10/8/4/32/6,10/8/4/32/7,10/16/4/32/6,2/8/4/32/6,18/8/4/32/6,74/8/4/32/6,68/8/4/32/6'
for tail in 0 24; do
  python3 -B run.py --stage first,fresh --exe v2shared 400000 2400000 9 "$tail" "$cases" > "$out/retry.cbp.9.$tail.csv"
  python3 -B v2.py v2shared 400000 2000000 9 "$tail" "$cases" > "$out/retry.v2.9.$tail.csv"
  python3 -B v2.py --manifest spec26_phase2.csv v2shared 400000 1800000 9 "$tail" "$cases" > "$out/retry.phase2.9.$tail.csv"
done

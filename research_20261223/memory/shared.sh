#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=${1:-.build/shared}
mkdir -p "$out"
make .build/v2shared
cases='10/8/0/32/0,10/8/2/32/0,10/8/2/32/1,10/16/2/32/1,1/8/2/32/1,2/8/2/32/1,18/8/2/32/1,34/8/2/32/1,74/8/2/32/1,68/8/2/32/1'
python3 -B run.py --stage first,fresh --exe v2shared 400000 2400000 9 0 "$cases" > "$out/shared.cbp.9.0.csv"
python3 -B v2.py v2shared 400000 2000000 9 0 "$cases" > "$out/shared.v2.9.0.csv"
python3 -B v2.py --manifest spec26_phase2.csv v2shared 400000 1800000 9 0 "$cases" > "$out/shared.phase2.9.0.csv"

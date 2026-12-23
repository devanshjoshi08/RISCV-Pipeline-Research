#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=${1:-.build/shared}
mkdir -p "$out"
make .build/v2shared
cases='10/8/4/32/6,68/8/4/32/6,130/8/4/32/6,132/8/4/32/6,136/8/4/32/6,260/8/4/32/6,644/8/4/32/6,648/8/4/32/6'
python3 -B run.py --stage first,fresh --exe v2shared 400000 2400000 9 0 "$cases" > "$out/group.cbp.9.0.csv"
python3 -B v2.py v2shared 400000 2000000 9 0 "$cases" > "$out/group.v2.9.0.csv"
python3 -B v2.py --manifest spec26_phase2.csv v2shared 400000 1800000 9 0 "$cases" > "$out/group.phase2.9.0.csv"

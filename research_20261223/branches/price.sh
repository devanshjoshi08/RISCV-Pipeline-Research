#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
SIMROOT=${SIMROOT:-/tmp/tc-slices.EDxG2BWK}
BASE=${1:-pip}
WINDOWS=${2:-ab}
c++ -std=c++17 -Wall -O3 -g0 price.cc -o price
out="price-${BASE}-${WINDOWS}.csv"
echo 'window,key,mode,conditional,miss,charge,switches,saved_misses,saved_charge,oracle_charge,oracle_misses,oracle_differential' > "$out"
for w in $(echo "$WINDOWS"|grep -o .); do
  grp=A; if [ "$w" = c ]; then grp=B; fi
  for wdir in "$SIMROOT"/modern/"$BASE$grp"/"$w"_*; do
   ./price "$(basename "$wdir")" "$wdir/timing.bin" >> "$out"
  done
done

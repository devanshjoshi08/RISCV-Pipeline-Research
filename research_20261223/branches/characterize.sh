#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
SIMROOT=${SIMROOT:-/tmp/tc-slices.EDxG2BWK}
BASE=${1:-pip}
WINDOWS=${2:-ab}
c++ -std=c++17 -Wall -O3 -g0 characterize.cc -o characterize
out="pcs-${BASE}-${WINDOWS}.csv"
echo 'window,pc,n,pred_t,taken,miss,charge,latency,taken_lat,miss_lat,solo,solo_lat,predN_lat,predT_lat' > "$out"
for w in $(echo "$WINDOWS"|grep -o .); do
  grp=A; if [ "$w" = c ]; then grp=B; fi
  for wdir in "$SIMROOT"/modern/"$BASE$grp"/"$w"_*; do
   ./characterize "$(basename "$wdir")" "$wdir/timing.bin" >> "$out"
  done
done

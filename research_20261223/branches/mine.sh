#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
SIMROOT=${SIMROOT:-/tmp/tc-slices.EDxG2BWK}
BASE=${1:-pip}
WINDOWS=${2:-a}
DELAY=${3:-4}
MODE=${4:-decode}
c++ -std=c++17 -Wall -O3 -g0 mine.cc -o mine
out="mine-${BASE}-${WINDOWS}-${DELAY}-${MODE}.csv"
echo 'window,pc,group,idx,n,miss,charge,switches,saved_misses,saved_charge,val_switches,val_misses_saved,val_charge_saved' > "$out"
for w in $(echo "$WINDOWS"|grep -o .); do
  grp=A; if [ "$w" = c ]; then grp=B; fi
  for wdir in "$SIMROOT"/modern/"$BASE$grp"/"$w"_*; do
   ./mine "$(basename "$wdir")" "$wdir/timing.bin" "$DELAY" "$MODE" >> "$out"
  done
done

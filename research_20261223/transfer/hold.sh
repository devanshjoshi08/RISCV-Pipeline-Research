#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
sh transfer/build.sh run
export VECLIB_MAXIMUM_THREADS=1
cd scratch/parler
for k in 50 0;do
  for w in 4 2;do
    p="../../transfer/w${w}k${k}.a"
    SWEEP_WARM=16 ./run 8 "$w" 32 "$k" 294683 0 1 2 4 5 6 7 9 >"$p.csv"
    python3 -B ../../sweeps/score.py "$p.csv"|tee "$p.txt"
  done
done

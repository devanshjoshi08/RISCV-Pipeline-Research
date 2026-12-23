#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
sh sweeps/build.sh
export VECLIB_MAXIMUM_THREADS=1
cd frontier/music
for top in 0 50; do
    for w in 4 2 6; do
        name=../../sweeps/w${w}k${top}
        SWEEP_OFFSET=8 ../../scratch/sweeps/test 12 "$w" 32 "$top" 238917 0 1 2 4 5 6 7 9 >"$name.a.csv"
        python3 -B ../../sweeps/score.py "$name.a.csv" | tee "$name.a.txt"
    done
done

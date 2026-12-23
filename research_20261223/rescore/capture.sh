#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
root=$PWD
mkdir -p scratch/rescore
export VECLIB_MAXIMUM_THREADS=1
for src in sweeps transfer;do
  "${CXX:-clang++}" -std=c++20 -O3 -ffp-contract=off -Wall -Wextra -Werror -Wno-sign-compare -DSWEEP_RECORD "$src/run.cc" -framework Accelerate -o "scratch/rescore/$src"
done
collect(){
    tag=$1
    SWEEP_OFFSET=$2 SWEEP_RECORD="$root/scratch/rescore/$tag.bin" "$root/scratch/rescore/$src" "$3" 4 32 "$4" "$5" 5 9 >"$root/rescore/$tag.csv"
    python3 -B "$root/sweeps/score.py" "$root/rescore/$tag.csv"
}
src=sweeps;cd "$root/frontier/music"
collect music-a 0 20 0 3811
collect music-t 0 20 50 358819
src=transfer;cd "$root/scratch/parler"
collect voice-a 0 12 0 182517
collect voice-t 0 12 50 155183

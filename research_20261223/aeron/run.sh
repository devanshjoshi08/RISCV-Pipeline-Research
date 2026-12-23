#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
sh aeron/build.sh stream
out=$(mktemp -d scratch/aeron/sweep.XXXXXX)
echo "$out"
for seed in 47191 51794 99028;do
 scratch/aeron/stream "$seed" 12 >"$out/stream$seed.csv"
done
python3 -B aeron/score.py "$out"/stream*.csv >"$out/results.txt"
head -22 "$out/results.txt"

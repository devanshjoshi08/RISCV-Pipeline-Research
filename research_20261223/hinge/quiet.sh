#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
sh hinge/build.sh quiet
for seed in 71211 99543 50094;do
 scratch/hinge/quiet 10 "$seed" >"hinge/quiet$seed.csv"
done
python3 -B hinge/quiet.py hinge/quiet*.csv >hinge/quiet.txt
head -20 hinge/quiet.txt

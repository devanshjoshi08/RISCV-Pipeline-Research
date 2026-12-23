#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
sh hinge/build.sh phase
for seed in 763431 571682 781745;do
   scratch/hinge/phase "$seed" 12 > "hinge/phase$seed.csv"
   python3 -B hinge/sender.py "hinge/phase$seed.csv" >"hinge/phase$seed.txt"
done
head -11 hinge/phase763431.txt

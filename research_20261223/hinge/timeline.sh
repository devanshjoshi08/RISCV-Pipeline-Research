#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 -B hinge/timeline.py
sh hinge/build.sh timeline
for seed in 57939 93866 18387; do
   scratch/hinge/timeline 10 "$seed" >"hinge/timeline$seed.csv"
   python3 -B hinge/report.py "hinge/timeline$seed.csv" >"hinge/timeline$seed.txt"
done
cat hinge/timeline57939.txt

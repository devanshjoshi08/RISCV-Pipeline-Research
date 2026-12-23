#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
sh hinge/build.sh location
for seed in 57119 83181 11193;do
   scratch/hinge/location 12 "$seed" >"hinge/location$seed.csv"
   python3 -B hinge/report.py "hinge/location$seed.csv" >"hinge/location$seed.txt"
done
cat hinge/location57119.txt

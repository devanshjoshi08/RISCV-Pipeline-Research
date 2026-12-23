#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
sh hinge/build.sh graph
for seed in 18289 19770 71098;do
 for lg in 12 16;do
  scratch/hinge/graph "$seed" "$lg" 12 >"hinge/graph${seed}.${lg}.csv"
 done
done
python3 -B hinge/graph.py hinge/graph*.*.csv >hinge/graph.txt
cat hinge/graph.txt

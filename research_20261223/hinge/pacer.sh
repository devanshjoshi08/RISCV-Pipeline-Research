#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 -B hinge/pacer.py
sh hinge/build.sh pacer
for seed in 74359 57239 17905;do
 for lg in 12 16;do
  scratch/hinge/pacer "$seed" "$lg" 10 >"hinge/pacer${seed}.${lg}.csv"
 done
done
python3 -B hinge/pacer_table.py hinge/pacer*.*.csv >hinge/pacer.txt
cat hinge/pacer.txt

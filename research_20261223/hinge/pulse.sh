#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 -B hinge/pulse.py
sh hinge/build.sh pulse
for seed in 50998 91751 137762;do
 scratch/hinge/pulse 7 "$seed" >"hinge/pulse$seed.csv"
done
python3 -B hinge/pulse_table.py hinge/pulse*.csv >hinge/pulse.txt
head -1 hinge/pulse.txt
sed -n '36,69p' hinge/pulse.txt

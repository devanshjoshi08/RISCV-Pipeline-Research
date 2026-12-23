#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 -B hinge/mix.py
sh hinge/build.sh mix
python3 -B hinge/mix_run.py
python3 -B hinge/mix_tables.py hinge/mix[0-9]*.csv >hinge/mix.txt
python3 -B hinge/stable.py hinge/mix[0-9]*.csv >hinge/mix-counts.txt
python3 -B hinge/mix_tables.py scratch/hinge/stable/mix[0-9]*.csv >hinge/mix-stable.txt
grep geomean hinge/mix.txt

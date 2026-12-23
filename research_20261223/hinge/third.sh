#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
sh hinge/build.sh third
for s in 79411 68897 80692; do
    scratch/hinge/third 7 "$s" >hinge/third"$s".csv
done
python3 -B hinge/third_table.py hinge/third[0-9]*.csv >hinge/third.txt
python3 -B hinge/third_table.py --stable hinge/third[0-9]*.csv >hinge/third-stable.txt
head -35 hinge/third.txt

#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
for gap in 1 8 256; do
    sed "s/resp=req+256/resp=req+$gap/" hinge/mix.cc >"hinge/layout$gap.cc"
    sh hinge/build.sh "layout$gap"
    for seed in 18083 29816 90471;do
        scratch/hinge/layout$gap "$seed" 8 >"hinge/layout$gap.$seed.csv"
    done
    python3 -B hinge/mix_tables.py hinge/layout"$gap".*.csv >"hinge/layout$gap.txt"
    echo "$gap";grep 'mixed 28' "hinge/layout$gap.txt"
done

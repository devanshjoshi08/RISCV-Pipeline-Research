#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
out=scratch/cohort
mkdir -p "$out"
for exe in gauss music kernel
do
    flag=-ffp-contract=off
    if test "$exe" = gauss;then flag=-fno-fast-math;fi
    "${CXX:-clang++}" -std=c++20 -O3 "$flag" -Wall -Wextra -Werror "cohort/$exe.cc" -o "$out/$exe"
done
"$out/gauss" 130000 921199 >cohort/gauss.csv
python3 -B cohort/gauss_check.py >cohort/gauss.txt
"$out/music" > cohort/curves.csv
python3 -B cohort/rounds.py >cohort/rounds.txt
"$out/kernel" 6 16 5 13343 >cohort/kernel6.csv
"$out/kernel" 8 16 5 742201 >cohort/kernel8.csv
python3 -B cohort/kernel.py >cohort/kernel.txt

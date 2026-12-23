#!/bin/sh
# Usage: nice -n 14 sh repeat_barrier.sh
set -eu
cd "$(dirname "$0")"
sh ann/get.sh
sh ann/getfashion.sh
out=$(mktemp -d .build/barrier-run.XXXXXXXX)
echo "New files in $out"
for program in progress barrier row rolling blocked;do
  for input in S F;do
    flags=
    count=65536
    queries=96
    if [ "$input" = F ]; then flags=-DFASHION;count=8192;queries=64;fi
    case "$program$input" in
      rollingF|blockedS) continue ;;
      rollingS) stem=bounded ;;
      blockedF) stem=blocked ;;
      *) stem=$program$input ;;
    esac
    c++ -std=c++20 -O3 -Wall -Wextra -Wpedantic $flags -isystem .build/ann/hnswlib-0.8.0 "ann/$program.cpp" -lz -o "$out/$program$input"
    "$out/$program$input" "$count" "$queries" 12 64 16 64 128 > "$out/ann.$stem.csv"
    cmp "$out/ann.$stem.csv" "data/ann.$stem.csv"
  done
done
python3 -B ann/rowcheck.py "$out"

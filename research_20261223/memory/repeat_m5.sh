#!/bin/sh
# Timing data varies. Compare ratios and controls, never require matching elapsed times.
set -eu
cd "$(dirname "$0")"
mkdir -p .build
out=$(mktemp -d .build/m5-repeat.XXXXXX)
printf 'New isolated timing files under %s\n' "$out"
cxx=${CXX:-c++}
"$cxx" --version
"$cxx" -O3 -std=c++20 ../audit/m5_wait.cc ../audit/m5_wait.S -o "$out/m5_private"
"$out/m5_private" 127 > "$out/m5_wait127.csv"
python3 -B ../audit/m5_wait_score.py "$out/m5_wait127.csv" > "$out/m5_wait127.txt"
"$cxx" -O3 -std=c++20 wait/receipt.cc ../audit/m5_wait.S -o "$out/m5_receipt"
"$out/m5_receipt" 537241 > "$out/m5_receipt.csv"
python3 -B wait/check.py "$out/m5_receipt.csv" > "$out/m5_receipt.txt"
FIRST=8 python3 -B wait/width.py "$out"
FIRST=4 python3 -B wait/width.py "$out"
python3 -B wait/edges.py build
python3 -B wait/edges.py "$out" 923041
mkdir -p "$out/m5repeat"
python3 -B wait/edges.py "$out/m5repeat" 91348
python3 -B wait/sink.py "$out"
for s in 540190 457771 119591; do
    .build/unused "$s" > "$out/m5_unused_$s.csv"
    python3 -B wait/check.py "$out/m5_unused_$s.csv" > "$out/m5_unused_$s.txt"
done
python3 -B wait/classify.py build
python3 -B wait/classify.py "$out" 82407 31115 54019
python3 -B wait/direct.py build
python3 -B wait/direct.py "$out" 10731 20119 50075 > "$out/m5_direct_all.txt"
python3 -B wait/compare.py "$out"

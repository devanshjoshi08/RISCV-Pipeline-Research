#!/bin/sh
set -eu
for src in access orient local simple rival; do c++ -std=c++20 -O3 "$src.cc" -o "$src"; done
for p in bf16 held; do
 for src in access local simple rival; do
    python3 bf16.py panel "$p.csv" | "./$src" | cmp - "${src}_$p.csv"
 done
done
python3 bf16.py panel slabs.csv | ./local 1 | cmp - local_slabs.csv
python3 bf16.py panel slabs.csv | ./orient | cmp - orient.csv
python3 rank.py

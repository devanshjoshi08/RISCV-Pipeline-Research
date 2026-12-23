#!/bin/sh
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d .build/stopp.XXXXXX)
echo "New outputs in $d"
c++ -std=c++20 -O3 -Wall -Wextra -Wpedantic -I/opt/homebrew/opt/zstd/include ptrstore/aged.cpp -L/opt/homebrew/opt/zstd/lib -lzstd -o "$d/aged"
TOP=1 "$d/aged" 1500000 300000 ../scratch/traces/spec26/*.zstprefix > "$d/stopp.aged.csv" 2> "$d/stopp.top.csv"
TOP=1 "$d/aged" 1500000 300000 ../scratch/traces/spec26_phase2/*.zstprefix > "$d/stopp.aged2.csv" 2> "$d/stopp.top2.csv"
for f in "$d"/*.csv;do cmp "$f" "data/$(basename "$f")";done
python3 -B ptrstore/report.py "$d"/stopp.aged*.csv

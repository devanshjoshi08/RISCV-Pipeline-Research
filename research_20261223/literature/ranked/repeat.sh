#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p ../.work
nice -n 15 python3 -B chain.py > chain.csv
nice -n 15 python3 -B timing.py > timing.txt
clang++ -O2 -std=c++20 -dynamiclib native.cc -o ../.work/rank_native.dylib
nice -n 15 python3 -B native.py > native.csv

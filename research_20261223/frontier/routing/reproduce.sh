#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p work
python3 fetch.py
uv run --no-project --python 3.12 --with duckdb==1.4.4 python3 convert.py
for src in screen spread retention partition information check; do
 c++ -O3 -std=c++20 "$src.cc" -o "work/$src"
done
work/check
for name in sage olmo;do
 work/screen "$name" >"work/$name.csv"
 work/spread "$name" >"${name}_spread.csv"
 work/retention "$name" 11 >"${name}_retention.csv"
 work/partition "$name" 256 >"${name}_partition.csv"
 work/information "$name" 256 >"${name}_info.csv"
done
python3 capacity.py
python3 stress.py
for tool in capacities spreads retentionview partitions infos stressview;do python3 "$tool.py";done
# Conditional on the two prepared model archives and the audit binary proposal panel.
python3 confidence.py
python3 late.py
for tool in calibration unif batches; do
 uv run --no-project --python 3.12 --with numpy==2.4.2 python3 "$tool.py"
done
for tool in calibrateview unifview batchview;do python3 "$tool.py";done

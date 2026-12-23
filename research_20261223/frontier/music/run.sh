#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
python3 acquire.py
c++ -std=c++20 -O3 -ffp-contract=off run.cc -framework Accelerate -o work/run
work/run run 0 > run_check.csv
work/run k50 50 11377 > k50_check.csv

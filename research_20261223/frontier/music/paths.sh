#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
c++ -std=c++20 -O3 -ffp-contract=off run.cc -framework Accelerate -o work/run
work/run draft6 0 64739 6
work/run draft8 0 85577 8

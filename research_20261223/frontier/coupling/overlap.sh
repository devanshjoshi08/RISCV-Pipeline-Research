#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
c++ -O3 -std=c++20 -ffp-contract=off overlap.cc -framework Accelerate -o work/overlap
for s in 'smol360 direct 802' 'smol late 801' 'qwen late 803' 'smol early 804' 'qwen early 805'; do
 echo "$s"
 work/overlap $s
done

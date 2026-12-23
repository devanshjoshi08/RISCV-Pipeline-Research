#!/bin/sh
set -eu
cd "$(dirname "$0")"
{ sed '/^int main/d' forward.cc; cat series.cc; } | c++ -std=c++20 -O3 -ffp-contract=off -framework Accelerate -x c++ - -o series
dst=$(pwd)
cd ../../frontier/music
VECLIB_MAXIMUM_THREADS=1 "$dst"/series

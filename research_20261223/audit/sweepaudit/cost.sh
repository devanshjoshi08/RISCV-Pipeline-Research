#!/bin/sh
set -eu
cd "$(dirname "$0")"
c++ -std=c++20 -O3 -ffp-contract=off -framework Accelerate cost.cc -o cost
dst=$(pwd)
cd ../../frontier/music
VECLIB_MAXIMUM_THREADS=1 "$dst"/cost "$@"

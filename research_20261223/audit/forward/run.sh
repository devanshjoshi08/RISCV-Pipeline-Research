#!/bin/sh
set -eu
cd "$(dirname "$0")"
c++ -std=c++20 -O3 -ffp-contract=off -framework Accelerate forward.cc -o forward
dst=$(pwd)
cd ../../frontier/music
VECLIB_MAXIMUM_THREADS=1 "$dst"/forward

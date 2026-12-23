#!/bin/sh
set -eu
c++ -std=c++20 -O3 -ffp-contract=off -dynamiclib live.cc -o work/live.dylib
sh metal.sh live.py "${1:-4}" "${2:-32}"

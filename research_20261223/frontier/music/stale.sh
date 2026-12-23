#!/bin/sh
set -eu
c++ -std=c++20 -O3 -ffp-contract=off -dynamiclib live.cc -o work/live.dylib
sh metal.sh stale.py "${1:-8}" "${2:-4}" "${3:-0}"

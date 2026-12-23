#!/bin/sh
set -eu
c++ -std=c++20 -O3 -ffp-contract=off -dynamiclib shift.cc -o work/shift.dylib
sh metal.sh shift.py "${1:-8}" "${2:-4}" "${3:-187927}"

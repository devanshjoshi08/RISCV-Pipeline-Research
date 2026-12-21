#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
src=$(cd "${1:?pinned CBP checkout}" && pwd)
work=${2:?new scratch build}
mkdir "$work"
git -C "$src" archive 607496629452740887dc1b90a46834cc90dda1e0 | tar xf - -C "$work"
cd "$work"
make -C lib -j2 > lib-build.log 2>&1
cp cbp2016_tage_sc_l.h stock.h
c++ -std=c++17 -O3 cond_branch_predictor_interface.cc lib/libcbp.a -lz -o stock
cp "$here/readout.hpp" .
python3 -B "$here/patch.py"
for pair in 0:raw 1:literal 2:quantized; do
    c++ -std=c++17 -O3 -DTC_READOUT="${pair%%:*}" cond_branch_predictor_interface.cc lib/libcbp.a -lz -o "${pair#*:}"
done

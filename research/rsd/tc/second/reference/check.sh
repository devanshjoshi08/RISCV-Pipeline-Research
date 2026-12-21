#!/usr/bin/env bash
set -euo pipefail
ulimit -c 0
here=$(cd "$(dirname "$0")" && pwd)
cd "${1:?scratch build directory}"
for m in 0 1 2; do
    c++ -std=c++17 -O2 -fsanitize=undefined -fno-sanitize-recover=all -DTC_READOUT="$m" \
        -I. "$here/test.cc" lib/libcbp.a -lz -o "probe$m"
    "./probe$m"
done

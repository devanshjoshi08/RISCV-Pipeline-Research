#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
bash "$here/../cbp-time/build.sh" "$1" "$2"
cd "$2/cbp"
git apply "$here/period.patch"
c++ -std=c++17 -O3 cond_branch_predictor_interface.cc lib/libcbp.a -lz -o cbp
c++ -std=c++17 -O2 -DGZSTREAM_NAMESPACE=gz -Ilib "$here/../external/reader.cpp" lib/gzstream.cc -lz -o ../read

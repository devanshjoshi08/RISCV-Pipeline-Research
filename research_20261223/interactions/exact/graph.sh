#!/bin/sh
set -eu
CXX=${CXX:-clang++}
XZ=${XZ:-/opt/homebrew/opt/xz}
ZSTD=${ZSTD:-/opt/homebrew/opt/zstd}
CBP=${CBP:-/tmp/rsd-e18/cbp}
"$CXX" -O3 -fwrapv -Wall -std=c++20 -I"$XZ/include" -I"$ZSTD/include" -I"$CBP" -DGRAPH_INPUT exact/context.cc -L"$XZ/lib" -llzma -lz -L"$ZSTD/lib" -lzstd -o exact/graph.tmp
python3 aliases/run.py ../exact/graph.tmp ../exact/graph.csv graph

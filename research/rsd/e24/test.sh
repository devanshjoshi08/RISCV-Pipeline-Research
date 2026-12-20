#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
dest=$1
verilator --lint-only Table.sv
verilator --cc --exe --build --top-module CompactDirection --Mdir "$dest" --public-flat-rw -j 3 -CFLAGS "-std=c++17 -O3" Table.sv "$PWD/test.cpp"
"$dest/VCompactDirection"

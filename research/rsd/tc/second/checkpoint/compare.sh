#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
: > compare.log
for w in 7 64 71 80 87; do
    iverilog -g2012 -DWIDTH="$w" -DMAPPED="mapped_file$w" -s compare -o compare \
        "$src/compare.sv" RegFileRTL.sv cells.v "file$w.v"
    vvp compare >> compare.log
done
test "$(grep -c '^PASS' compare.log)" = 5

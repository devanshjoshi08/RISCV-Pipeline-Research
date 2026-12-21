#!/usr/bin/env bash
# Supplemental zero-delay checks for the exported global-route netlists.
set -euo pipefail
c++ -O2 -std=c++17 vectors.cpp -o directed-vectors
for d in phase_split phase12 raw_serial; do
    case $d in
        raw_serial) p=0 ;;
        phase_split) p=2 ;;
        phase12) p=12 ;;
    esac
    mkdir -p "$d/directed"
    (
        ./directed-vectors "$p" directed > "$d/directed/vectors.txt"
        cut -d' ' -f1-24 "$d/directed/vectors.txt" > "$d/directed/inputs"
        cmp phase_split/directed/inputs "$d/directed/inputs"
        iverilog -g2012 -s test -Ptest.N=512 -o "$d/directed/test" check.sv "$d/global.v" cells.v
        cd "$d/directed"
        vvp ./test
    ) > "$d/directed.test" 2>&1
    cat "$d/directed.test"
done

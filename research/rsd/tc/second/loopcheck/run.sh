#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d "${TMPDIR:-/tmp}/loopcheck.XXXXXXXX")
printf 'Scratch %s\n' "$work" >&2
cd "$work"
python3 -B "$here/extract.py"
verilator --cc --exe --build -j 1 --assert -Wno-fatal --top-module Probe \
    "$here/../loop/trip.sv" Lookup.sv Probe.sv "$here/test.cpp" \
    -CFLAGS "-std=c++17" > build.log 2>&1 || { tail -30 build.log >&2; exit 1; }
for mode in 0 1 2; do ./obj_dir/VProbe "+loop_rule=$mode" "$mode"; done

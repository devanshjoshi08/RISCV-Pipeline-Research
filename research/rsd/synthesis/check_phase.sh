#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out=$(mktemp -d /tmp/rsd-synthesis-phase-XXXXXXXX)
echo "Verilator files remain in $out"
cp phase_unit.sv phase.svh check_phase.cpp ../e23/phase.hpp "$out"
cd "$out"
verilator --cc --exe --build -j 1 --top-module phase_unit phase_unit.sv check_phase.cpp \
    -CFLAGS '-std=c++17' >build.log 2>&1 || { tail -40 build.log; exit 1; }
obj_dir/Vphase_unit

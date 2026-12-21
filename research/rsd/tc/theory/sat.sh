#!/bin/sh
set -eu
cd "$(dirname "$0")"
t="$(mktemp -d "${TMPDIR:-/tmp}/theory-sat.XXXXXXXX")"
trap 'rm -rf "$t"' EXIT
cp ../../synthesis/phase.svh ../run/union.svh invariant.sv "$t"
cd "$t"
export RAYON_NUM_THREADS=2
"${YOSYS:-yosys}" -V
for mode in 31 38 39 40 41; do
    echo "SAT mode=$mode"
    if ! "${YOSYS:-yosys}" -Q -T -p "read_verilog -sv -DMODE=$mode invariant.sv; prep -top invariant -flatten; opt; sat -verify -prove bad 0 -show past,y,h,actual,expected" >proof.log 2>&1; then
        tail -30 proof.log
        exit 1
    fi
    grep -E 'Solving problem|SAT proof' proof.log
    grep -q 'SUCCESS!' proof.log
done

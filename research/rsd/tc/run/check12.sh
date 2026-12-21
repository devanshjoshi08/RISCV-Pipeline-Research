#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
scratch=$(mktemp -d "${TMPDIR:-/tmp}/tc-miter.XXXXXXXX")
cp ../../synthesis/phase.svh split12.sv union.svh check12.sv "$scratch"
sed -n '1,/^endmodule/p' ../../synthesis/ahead.sv >"$scratch/select.sv"
cd "$scratch"
"${YOSYS:-yosys}" -Q -T -p "read_verilog -sv select.sv split12.sv check12.sv; prep -top miter12 -flatten; opt; sat -verify -prove bad 0 -show h,y0,y1,en0,en1,split,expect12" >proof.log
grep -E 'Solving problem|SAT proof' proof.log

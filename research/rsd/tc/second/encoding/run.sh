#!/usr/bin/env bash
# Run in a fresh scratch directory. Source checkout is read-only.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
soom=$(cd "${1:?pass path to clean SoomRV e680967754fc79d727e9919011e5cdcaee2cdb25}" && pwd)
py=${PYTHON:-python3.12}
export YOSYS=${YOSYS:-yowasp-yosys}
test ! -e slice
cp "$src"/{append.svh,project.svh,blocks.sv,hash_miter.sv,invariant.sv,fold_miter.sv,prove.ys,checker.cpp,check.sv,fold_check.sv} .
"$py" -B "$src/extract.py" "$soom"
"$py" -B "$src/folds.py" > folds.log
"$py" -B "$src/instrument.py" "$soom"
"$YOSYS" -Q -s prove.ys > proof.log 2>&1
"$py" -B "$src/map.py"
"$py" -B "$src/gates.py"
"$py" -B "$src/paths.py"
"${CXX:-c++}" -std=c++17 -O2 -Wall -Wextra -Werror checker.cpp -o checker
./checker > vectors.txt 2> integer.log
"$py" -B "$src/fold_vectors.py" > fold_vectors.txt
iverilog -g2012 -s fold_check -o fold_check fold_check.sv sim_fold_*.sv stride.v code.v shuffled.v cells.v
vvp fold_check > fold_check.log 2>&1
iverilog -g2012 -s check -o check check.sv simcone.sv raw.v long.v joint.v projection.v cells.v
vvp check > gate.log 2>&1
"$py" -B "$src/report.py"

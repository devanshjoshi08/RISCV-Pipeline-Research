#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
src=$(cd "${1:?SoomRV checkout}" && pwd)
d=${2:?new scratch directory}
mkdir "$d"
cd "$d"
python3 -B "$here/stage.py" "$src" > stages.log
verilator --version > version.txt
verilator --cc --exe --build --top-module bench --assert --threads 1 -j 2 \
    model.sv "$here/bench.sv" "$here/replay.cpp" > build.log 2>&1 || { tail -30 build.log; exit 1; }
obj_dir/Vbench > records.csv
python3 -B "$here/check.py" records.csv | cmp - "$here/summary.csv"

#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
in=$1
out=$2
native=$3
ordinary=$4
loop=$5
q=$6
ql=$7
mkdir "$out"
run_grid() {
    local name=$1 bin=$2
    shift 2
    python3 -B core/grid.py "$bin" "$in" "$out/$name" --new-inputs --jobs "${WORKERS:-6}" "$@" > "$out/$name.log"
}
run_grid native "$native" --native
run_grid sim "$ordinary"
run_grid guard "$loop" --loop
run_grid q "$q" --quant
run_grid qloop "$ql" --loop --quant

#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset RESP ROB LQ SQ DELAY DRAM NO_STORE FORWARD RAW_ID WAIT_LINE ENTRIES CAP
make .build/window .build/subsim
out=$(mktemp -d .build/subreplay.XXXXXX)
trap 'rm -rf "$out"' EXIT
python3 -B sub/run.py 1200000 200000 > "$out/window.csv"
python3 -B sub/sim.py 1200000 200000 > "$out/subsim.v1.csv"
cmp "$out/window.csv" data/window.csv
cmp "$out/subsim.v1.csv" data/subsim.v1.csv
awk -F, 'NR==1 || $2=="GAP-bfs" || $2=="GAP-pr" || $2=="Ligra-ligra_PageRankDelta.com" || $2=="GMS-gms.triangle_count.soc" || $2=="729.abc_r.sp0" || $2=="first_fp"' "$out/subsim.v1.csv" | cmp - data/subsim.first.csv
python3 -B sub/summary.py "$out/subsim.v1.csv"

#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset PAIR_EARLY PAIR_PRF PAIR_LOG CFG SOURCE EARLY ARMS WATCH_STAGES WATCH_WIDTH
export DETAIL=1 ACTUAL=1 WATCH_NO_RQ=1
out=$(mktemp -d .build/widthreplay.XXXXXX)
trap 'rm -rf "$out"' EXIT
python3 -B sub/trace26.py 706 707 708 729 777 > "$out/dpc_watch26.csv"
cmp "$out/dpc_watch26.csv" data/dpc_watch26.csv
python3 -B sub/summarize_pair.py "$out/dpc_watch26.csv"

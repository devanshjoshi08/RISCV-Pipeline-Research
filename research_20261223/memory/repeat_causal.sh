#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset PAIR_PRF PAIR_EARLY CFG SOURCE EARLY WATCH_CAUSAL WATCH_EDGES WATCH_STAGES WATCH_WIDTH WATCH_EMIT ARMS PHASE2 CAUSAL_LEVELS
mkdir -p .build
out=$(mktemp -d .build/causal.XXXXXX)
trap 'rm -rf "$out"' EXIT
export CAUSAL_TMP="$PWD/$out" WATCH_NO_RQ=1
stages(){
    name=dpc_causal$1.csv
    shift
    python3 -B sub/causal.py "$@" > "$out/$name"
    cmp "$out/$name" "data/$name"
}
score(){
    key=$1
    shift
    python3 -B sub/rollcausal.py "$@" > "$out/dpc_$key.csv" 2>"$out/dpc_${key}_events.txt"
    cmp "$out/dpc_$key.csv" "data/dpc_$key.csv"
    cmp "$out/dpc_${key}_events.txt" "data/dpc_${key}_events.txt"
}
python3 -B sub/rollcausal.py > "$out/dpc_select.csv"
cmp "$out/dpc_select.csv" data/dpc_select.csv
stages '' 708 729 777
score raw2 "$out/dpc_causal.csv"
cut -d, -f1-24 "$out/dpc_raw2.csv" | cmp - data/dpc_raw.csv
grep -v ' causality ' "$out/dpc_raw2_events.txt" | cmp - data/dpc_raw_events.txt
stages _top 706 723 753
score raw_valid "$out/dpc_causal_top.csv" "$out/dpc_causal.csv"
rm "$out/"*.gz
export PHASE2=1
stages _p2 706 708 734
score raw_p2 "$out/dpc_causal_p2.csv"
rm "$out/"*.gz
unset PHASE2
export CAUSAL_LEVELS=1,3,4 ARMS=0.0.0
stages _gate 706 723
score raw_gate "$out/dpc_causal_gate.csv"
rm "$out/"*.gz
export PHASE2=1
stages _gate_p2 708 706
score raw_gate_p2 "$out/dpc_causal_gate_p2.csv"

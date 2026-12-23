#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset PAIR_EARLY PAIR_PRF PAIR_LOG WATCH_NO_RQ DETAIL ACTUAL CFG SOURCE EARLY ARMS
out=$(mktemp -d .build/watchreplay.XXXXXX)
trap 'rm -rf "$out"' EXIT
serial='GMS-gms.k_clique_list_danisch_serial.soc'
x264='spec:625.x264_s'
replay(){
    part=$1
    shift
    python3 -B sub/pair.py "$@" > "$out/dpc_watch$part.csv"
    cmp "$out/dpc_watch$part.csv" "data/dpc_watch$part.csv"
    python3 -B sub/summarize_pair.py "$out/dpc_watch$part.csv"
}
replay 1 "$serial" 'Ligra-ligra_Triangle.com' 'Ligra-ligra_Radii.com' 'GAP-pr' "$x264" 'spec:602.gcc_s' 'spec:627.cam4_s' 'spec:600.perlbench_s'
export DETAIL=1
ARMS=0.0.0,1.0.0,0.2.0,1.2.0,2.0.0,3.0.0,4.0.0,6.0.0,7.0.0,0.0.3 replay 2 "$serial" "$x264"
export ACTUAL=1
WATCH_NO_RQ=1 ARMS=0.0.0,1.0.0,0.2.0,1.2.0,11.0.0,12.0.0 replay 3 "$serial" "$x264"
WATCH_NO_RQ=1 ARMS=0.0.0,1.2.0,11.2.0 replay 4 'late:625.x264_s' 'spec:641.leela_s' 'spec:623.xalancbmk_s' 'spec:607.cactuBSSN_s' 'spec:644.nab_s' 'spec:657.xz_s' 'Ligra-ligra_CF.com'

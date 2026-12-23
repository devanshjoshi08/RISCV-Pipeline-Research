#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p .build
out=$(mktemp -d .build/motifs.XXXXXX)
trap 'rm -rf "$out"' EXIT
unset MOTIF_STRICT FIELDS
python3 -B wait/motifs.py > "$out/m5_motifs.csv" 2> "$out/m5_motifs.log"
MOTIF_STRICT=1 python3 -B wait/motifs.py 714 734 706 > "$out/m5_motifsplus.csv" 2> "$out/m5_motifsplus.log"
MOTIF_STRICT=1 python3 -B wait/motifs.py 710 723 735 753 > "$out/m5_motifscalls.csv" 2> "$out/m5_motifscalls.log"
python3 -B wait/caller.py "$out/m5_motifs.csv" "$out/m5_motifscalls.csv" > "$out/m5_caller.csv" 2> "$out/m5_caller.txt"
FIELDS=1 python3 -B wait/caller.py "$out/m5_motifs.csv" "$out/m5_motifscalls.csv" > "$out/m5_callerfields.csv" 2> "$out/m5_callerfields.txt"
for p in "$out"/*; do cmp "$p" "data/$(basename "$p")"; done
python3 -B wait/count.py "$out/m5_motifs.csv"

#!/bin/bash
set -eu
ulimit -c 0
model=$1
inputs=$2
out=$3
python3 -B build.py "$model" "$out"
for p in smaz quadsort tinyregex; do
 date
 TIMING="$out/$p.bin" "$out/observe" "$inputs/$p.trace" "+ROM=$inputs/$p.hex" +loop_rule=1 +window=0 >"$out/$p.log"
 tail -1 "$out/$p.log"
done

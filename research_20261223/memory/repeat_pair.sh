#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d .build/pair.XXXXXX)
for src in pairs loadpairs;do
 c++ -std=c++20 -O3 -Wall -Wextra -Wpedantic symbols/$src.cpp -lz -o .build/$src
done
DUMP=1 python3 -B run.py --stage first,fresh,adj --exe pairs > "$out/symbol.pairs.csv" 2> "$out/symbol.pair_sites.csv"
python3 -B run.py --stage first,fresh,adj --exe loadpairs > "$out/symbol.loadpairs.csv"
MODES=0,3,7 python3 -B symbols/native.py --build int_1_0 media_0_0 web_0_0 int_0_0 infra_0_0 compress_0_0 fp_0_0 media_1_0 web_1_0 infra_1_0 compress_1_0 fp_1_0 > "$out/symbol.native.csv"
MODES=0,1,2,3,7,8,11,15 python3 -B symbols/native_control.py --build int_1_0 web_1_0 infra_1_0 media_0_0 compress_0_0 > "$out/symbol.native.fixed.csv"
python3 -B symbols/source.py --build --all > "$out/symbol.source.csv" 2> "$out/symbol.source.txt"
c++ -std=c++20 -O3 -Wall -Wextra -Wpedantic symbols/witness.cpp -lz -o .build/pair_witness
.build/pair_witness ../scratch/traces/cbp/int_1_0.gz ../scratch/traces/cbp/compress_1_0.gz > "$out/symbol.witness.txt"
for f in "$out"/*; do cmp "data/$(basename "$f")" "$f"; done

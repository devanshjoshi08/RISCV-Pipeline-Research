#!/bin/bash
# Inputs from e19/reproduce.sh, the additional RV32 and external datasets and e22/build.sh.
set -euo pipefail
cd "$(dirname "$0")/.."
export LC_ALL=C
w=$1
out=$(mktemp -d "${TMPDIR:-/tmp}/screen.XXXXXXXX")
c++ -O3 -std=c++17 e20/fast.cpp -o "$out/fast"
"$out/fast" 0 "$w"/trace0/*.br | cmp - e20/screen.csv
c++ -O3 -std=c++17 e21/screen.cpp -o "$out/e21"
for pad in 0 4 64 256; do
  "$out/e21" "$w/trace$pad"/*.br | cmp - "e21/screen$pad.csv"
done
c++ -O3 -std=c++17 -I"$w/e22a/Processor/Src" e22/transfer.cpp -o "$out/transfer"
"$out/transfer" 0 "$w"/trace0/*.br | cmp - e22/devtrace.csv
"$out/transfer" 0 "$w"/exttrace/*.br | cmp - e22/testtrace.csv
"$out/transfer" 400000 "$w"/cbp-traces/*.br | cmp - e22/external.csv
c++ -O3 -std=c++17 e23/screen.cpp -o "$out/e23"
"$out/e23" 0 "$w"/trace0/*.br "$w"/exttrace/*.br | cmp - e23/rv23.csv
"$out/e23" 400000 "$w"/cbp-traces/*.br | cmp - e23/cbp23.csv
c++ -O3 -std=c++17 champ/test.cpp -o "$out/champ"
"$out/champ" "$w"/specbranches/*.br |cmp - champ/results.csv
echo 'Serial development and first-region screens reproduced.'

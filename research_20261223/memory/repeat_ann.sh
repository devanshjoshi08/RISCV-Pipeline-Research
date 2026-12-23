#!/bin/sh
# Usage: sh repeat_ann.sh [core|all]
set -eu
cd "$(dirname "$0")"
sh ann/get.sh
sh ann/getfashion.sh
out=$(mktemp -d .build/ann-run.XXXXXXXX)
echo "New files in $out"
compile_ann(){
  name=$1
  opt=$2
  flags=
  if [ "$opt" = f ];then flags=-DFASHION;fi
  c++ -std=c++20 -O3 -Wall -Wextra -Wpedantic $flags -isystem .build/ann/hnswlib-0.8.0 "ann/$name.cpp" -lz -o "$out/$name$opt"
}
for opt in s f;do
 compile_ann packed "$opt"
 compile_ann codec "$opt"
 compile_ann traffic "$opt"
done
"$out/codecs" 65536 192 > "$out/codecS.txt" 2>&1
"$out/codecf" 8192 96 > "$out/codecF.txt" 2>&1
"$out/packeds" 65536 192 12 64 16 64 128 > "$out/ann.packedS.csv"
"$out/packedf" 8192 96 12 64 16 64 128 > "$out/ann.packedF.csv"
SCHEME=4 MIB=4 "$out/traffics" 65536 192 12 64 16 64 128 > "$out/ann.traffic64.csv"
SCHEME=1 MIB=4 "$out/trafficf" 8192 96 12 64 16 64 128 > "$out/ann.trafficfp.csv"
if [ "${1:-core}" = all ];then
 for name in lazy screen waves rolling;do compile_ann "$name" s;done
 compile_ann lazy f
 "$out/screens" 16384 128 12 64 16 64 128 > "$out/ann.sift16.csv"
 "$out/lazys" 16384 128 12 64 16 64 128 > "$out/ann.lazy16.csv"
 "$out/lazys" 65536 192 12 64 16 64 128 > "$out/ann.lazy64.csv"
 "$out/lazyf" 8192 96 12 64 16 64 128 > "$out/ann.lazyf.csv"
 MIB=2 "$out/traffics" 16384 128 12 64 16 64 128 > "$out/ann.traffic16.csv"
 MIB=4 LINE=128 "$out/traffics" 65536 192 12 64 16 64 128 > "$out/ann.traffic64w.csv"
 MIB=4 SCHEME=4 "$out/trafficf" 8192 96 12 64 16 64 128 > "$out/ann.trafficf.csv"
 "$out/wavess" 65536 192 12 64 16 64 128 > "$out/ann.waves64.csv"
 "$out/rollings" 65536 96 12 64 16 64 128 > "$out/ann.bounded.csv"
fi
for f in "$out"/*.csv;do cmp "$f" "data/$(basename "$f")";done
python3 -B ann/crosscheck.py
python3 -B ann/tscore.py "$out/ann.traffic64.csv" "$out/ann.trafficfp.csv"

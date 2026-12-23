#!/bin/sh
set -eu
cd "$(dirname "$0")"
ATT=$PWD
cd ../../memory
for t in s f; do
 flag=
 if test "$t" = f; then flag=-DFASHION; fi
 c++ -std=c++20 -O3 $flag -isystem .build/ann/hnswlib-0.8.0 "$ATT/build.cpp" -lz -o "$ATT/build$t.tmp"
done
"$ATT/builds.tmp" 65536 192 > "$ATT/sift.tmp"
"$ATT/buildf.tmp" 8192 96 > "$ATT/fashion.tmp"
cd "$ATT"
shasum -a 256 sift.tmp fashion.tmp > cache.txt

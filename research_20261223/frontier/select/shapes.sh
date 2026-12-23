#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
python3 target_headers.py
for tag in smol qwen; do
 inc=cache; d=.; name=target
 if [ "$tag" = qwen ]; then inc=cache/qbuild; d=cache/qbuild; name=qtarget;fi
 c++ -std=c++20 -O3 -fobjc-arc -ffp-contract=off -I"$inc" -I"$d" target.mm -framework Accelerate -framework Foundation -framework Metal -framework MetalPerformanceShaders -o "cache/$name"
 for tile in 32 64 16; do
    "cache/$name" 2 16 "$tile" > "$name$tile.tmp"
    mv "$name$tile.tmp" "$name$tile.csv"
 done
done

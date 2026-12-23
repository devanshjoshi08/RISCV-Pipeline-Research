#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
python3 speed_headers.py
for tag in smol qwen; do
 inc=cache; d=.; name=gpu
 if [ "$tag" = qwen ]; then inc=cache/qbuild; d=cache/qbuild; name=qgpu;fi
 c++ -std=c++20 -O3 -fobjc-arc -ffp-contract=off -I"$inc" -I"$d" gpu.mm -framework Accelerate -framework Foundation -framework Metal -framework MetalPerformanceShaders -o "cache/$name"
 "cache/$name" "$@" > "$name.tmp" && mv "$name.tmp" "$name.csv"
done

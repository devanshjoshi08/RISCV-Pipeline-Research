#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
python3 reject_headers.py
python3 ceiling.py
for tag in smol qwen; do
 inc=cache; d=.; name=ceiling
 if [ "$tag" = qwen ]; then inc=cache/qbuild; d=cache/qbuild; name=qceiling;fi
 c++ -std=c++20 -O3 -fobjc-arc -ffp-contract=off -I"$inc" -I"$d" -x objective-c++ - < cache/ceiling.mm -framework Accelerate -framework Foundation -framework Metal -framework MetalPerformanceShaders -o "cache/$name"
 "cache/$name" "$@" > "$name.tmp"
 mv "$name.tmp" "$name.csv"
done

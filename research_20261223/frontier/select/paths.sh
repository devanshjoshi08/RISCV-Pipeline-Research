#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
cp paths.cc cache/qbuild/paths.cc
for tag in smol qwen; do
 src=paths.cc; name=paths
 if [ "$tag" = qwen ]; then src=cache/qbuild/paths.cc; name=qpaths;fi
 c++ -std=c++20 -O3 -ffp-contract=off "$src" -framework Accelerate -o "$name"
 "./$name" > "$name.tmp" && mv "$name.tmp" "$name.csv"
done

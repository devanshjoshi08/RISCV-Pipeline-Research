#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
cp tree.cc cache/qbuild/tree.cc
for name in smol qwen; do
 src=tree.cc
 exe=tree
 if [ "$name" = qwen ]; then src=cache/qbuild/tree.cc; exe=qtree; fi
 c++ -std=c++20 -O3 -ffp-contract=off "$src" -framework Accelerate -o "$exe"
 for mode in binary beam; do "./$exe" "$mode" 2> "cache/$name.$mode.log"; done
done
shasum -a 256 cache/*.tree

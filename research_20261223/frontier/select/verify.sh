#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
cp verify.cc cache/qbuild/verify.cc
for tag in smol qwen; do
 src=verify.cc; name=verify
 if [ "$tag" = qwen ]; then src=cache/qbuild/verify.cc; name=qverify;fi
 c++ -std=c++20 -O3 -ffp-contract=off "$src" -framework Accelerate -o "$name"
 "./$name" > "$name.tmp" && mv "$name.tmp" "$name.csv"
done

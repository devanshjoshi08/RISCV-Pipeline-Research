#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
python3 speed_headers.py
sed '/^int main(/,$d' chase.cc > cache/original.hh
cp cache/original.hh cache/qbuild/original.hh
for tag in smol qwen; do
 inc=cache; d=.; name=lazy
 if [ "$tag" = qwen ]; then inc=cache/qbuild; d=cache/qbuild; name=qlazy;fi
 c++ -std=c++20 -O3 -ffp-contract=off -I"$inc" -I"$d" lazy.cc -framework Accelerate -o "cache/$name"
 "cache/$name" "$@" > "$name.tmp" && mv "$name.tmp" "$name.csv"
done

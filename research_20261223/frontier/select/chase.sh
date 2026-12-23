#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
python3 speed_headers.py
for tag in smol qwen; do
 inc=cache; d=.; name=chase
 if [ "$tag" = qwen ]; then inc=cache/qbuild; d=cache/qbuild; name=qchase;fi
 c++ -std=c++20 -O3 -ffp-contract=off -I"$inc" -I"$d" chase.cc -framework Accelerate -o "cache/$name"
 "cache/$name" "$@" > "$name.tmp" && mv "$name.tmp" "$name.csv"
done

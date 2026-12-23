#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
python3 body_headers.py
for tag in smol qwen; do
 inc=cache; d=.; name=body
 if [ "$tag" = qwen ]; then inc=cache/qbuild; d=cache/qbuild; name=qbody;fi
 c++ -std=c++20 -O3 -ffp-contract=off -I"$inc" -I"$d" body.cc -framework Accelerate -o "cache/$name"
 "cache/$name" "$@" > "$name.tmp" && mv "$name.tmp" "$name.csv"
done

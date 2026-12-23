#!/bin/sh
set -eu
cd "$(dirname "$0")"
S=../scratch/callback
mkdir -p "$S"
CXX=${CXX:-clang++}
"$CXX" --version
for v in 0 1; do
    if test "$v" = 0; then
        set -- -O3 -mcpu=native caller.cc services.cc driver.cc
    else
        set -- -O2 -fno-stack-protector driver.cc services.cc caller.cc
    fi
    "$CXX" -std=c++20 "$@" -o "$S/t$v"
    otool -tvV "$S/t$v" > "$S/code$v.s"
    "$S/t$v" "$((613872+v))" > "out$v.csv"
done

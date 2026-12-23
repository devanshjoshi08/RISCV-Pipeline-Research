#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=${1:-.build/x}
mkdir -p "$out"
for src in kernels edge collision fused fusedbase; do
clang -target x86_64-unknown-linux-gnu -O2 -ffreestanding -fno-stack-protector -fno-unwind-tables -fno-asynchronous-unwind-tables -fno-vectorize -fno-slp-vectorize -fno-pic -fno-jump-tables -mno-sse -mno-sse2 -mno-red-zone -fno-builtin -c "$src.c" -o "$out/$src.o"
done

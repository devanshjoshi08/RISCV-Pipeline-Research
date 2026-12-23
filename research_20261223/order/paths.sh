#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export MLX_ENABLE_TF32=0
for n in 64 128;do
    sh order/python.sh order/paths.py "$n" 8 > "order/p$n.csv"
done

#!/bin/sh
set -eu
cd "$(dirname "$0")"
export MLX_ENABLE_TF32=0
sh ../../order/python.sh bench.py 24 1 > bench16.csv
sh ../../order/python.sh bench.py 24 0 > bench32.csv

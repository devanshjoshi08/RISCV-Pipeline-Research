#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export MLX_ENABLE_TF32=0
sh order/python.sh order/bench.py >order/bench.csv 2>order/bench.log
python3 -B order/summary.py order/bench.csv |tee order/bench.txt

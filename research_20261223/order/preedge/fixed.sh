#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export MLX_ENABLE_TF32=0
case "$1" in
  check) sh order/python.sh order/strict.py >order/strict.fixed.txt;cat order/strict.fixed.txt;;
  run)
    shasum -c order/fixed.sha256
    sh order/python.sh order/bench.py >order/bench.fixed.csv 2>order/bench.fixed.log
    python3 -B order/summary.py order/bench.fixed.csv |tee order/bench.fixed.txt;;
esac

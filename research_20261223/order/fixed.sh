#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export MLX_ENABLE_TF32=0
mkdir -p scratch/order
out=$(mktemp -d scratch/order/repeat.XXXXXX)
echo "Output at $out" >&2
shasum -a 256 -c order/current.sha256
case "${1:-check}" in
  check)
      sh order/python.sh order/edges.py >"$out/edges.txt"
      sh order/python.sh order/strict.py >"$out/strict.txt"
      diff -u order/strict.fixed.txt "$out/strict.txt"
      cat "$out/edges.txt" "$out/strict.txt";;
  run)
      sh order/python.sh order/bench.py >"$out/bench.csv" 2>"$out/bench.log"
      python3 -B order/summary.py "$out/bench.csv" > "$out/bench.txt"
      cat "$out/bench.txt";;
  *) echo "Usage: sh order/fixed.sh [check|run]" >&2;exit 2;;
esac

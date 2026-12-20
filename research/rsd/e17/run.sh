#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
core=$1
old=$2
extra=$3
layouts=$4
work=$5
mkdir "$work"
export JOBS=${JOBS:-4}
python3 -B e14/run.py "$core" "$old" "$extra" "$work/0" --banks e14/summary.csv
for pad in 4 64 256; do
    python3 -B e14/run.py "$core" "$layouts/old$pad" "$layouts/ext$pad" "$work/$pad" --relocated --banks "e16/$pad/summary.csv"
done

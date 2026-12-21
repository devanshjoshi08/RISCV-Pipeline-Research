#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
mkdir "$1"
for group in confirmation new9 old45; do
    case "$group" in confirmation) in=$5;; new9) in=$4;; old45) in=$3;; esac
    python3 -B core/grid.py "$2" "$in" "$1/$group" --new-inputs --loop --quant --exit-quant --jobs 5 >"$1/$group.log"
done

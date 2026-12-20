#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
core=$1
base=$2
suite=$3
output=$4
mkdir "$output"
for pad in 4 64 256; do
    mkdir "$output/pad$pad"
    cp "$suite/suite.tgz" "$output/pad$pad/"
    "${UNICORN_PYTHON:-python3}" workloads/run.py "$core/Processor" "$output/pad$pad" --prepare --pad "$pad"
    python3 experiments/run.py E9 "$core" "$base" "$output/cases$pad" "$output/pad$pad"
done

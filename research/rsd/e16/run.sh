#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
core=$1
suite=$2
extra=$3
layouts=$4
work=$5
upython=${UNICORN_PYTHON:-python3}
mkdir "$work"
for pad in 4 64 256; do
    mkdir "$work/ext$pad" "$work/old$pad"
    cp "$suite/suite.tgz" "$work/ext$pad/"
    "$upython" -B holdout/prepare.py "$core/Processor" "$work/ext$pad" --pad "$pad"
    cp "$layouts/pad$pad/"*.hex "$layouts/pad$pad/"*.elf "$layouts/pad$pad/reference.csv" "$work/old$pad/"
    "$upython" -B e16/reference.py "$suite" "$work/old$pad" "$pad"
    "$upython" -B e16/reference.py "$extra" "$work/ext$pad" "$pad"
done
for pad in 4 64 256; do
    python3 -B e14/run.py "$core" "$work/old$pad" "$work/ext$pad" "$work/run$pad" --relocated
done

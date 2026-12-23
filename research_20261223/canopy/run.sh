#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p scratch/canopy
(cd frontier/select && shasum -a 256 -c trees.sha256)
c++ -std=c++20 -Wall -Wextra -O3 -ffp-contract=off canopy/scan.cc -framework Accelerate -o scratch/canopy/scan
export VECLIB_MAXIMUM_THREADS=1
for m in smol qwen; do
 for f in beam binary; do
  bin="scratch/canopy/$m.$f.csv"
  scratch/canopy/scan "$m" "$f" 16 16 >"$bin"
  test "$(wc -l <"$bin")" -eq 1041
  cp "$bin" "canopy/$m.$f.csv"
 done
done

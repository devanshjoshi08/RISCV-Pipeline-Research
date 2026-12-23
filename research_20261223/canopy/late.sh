#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p scratch/canopy
(cd frontier/select && shasum -a 256 -c late.sha256)
c++ -std=c++20 -Wall -Wextra -O3 -ffp-contract=off canopy/scan.cc -framework Accelerate -o scratch/canopy/extended
export VECLIB_MAXIMUM_THREADS=1
for m in smol qwen;do
 for f in latebeam latebinary;do
  bin="scratch/canopy/$m.$f.csv"
  scratch/canopy/extended "$m" "$f" 16 16 extended >"$bin"
  test "$(wc -l <"$bin")" -eq 1041
  cp "$bin" "canopy/$m.$f.csv"
 done
done

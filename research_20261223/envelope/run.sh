#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p scratch/envelope
c++ -O3 -Wall -Wextra -ffp-contract=off -std=c++20 envelope/test.cc -framework Accelerate -o scratch/envelope/test
export VECLIB_MAXIMUM_THREADS=1
for model in smol qwen;do
 for level in early late;do
  for width in 2 4;do
   tag="${model}_${level}_${width}"
   echo "$tag"
   scratch/envelope/test "$model" "$level" "$width" "scratch/envelope/$tag.csv" >"scratch/envelope/$tag.path"
   cmp "audit/reject_${tag}_paths.csv" "scratch/envelope/$tag.path"
   cp "scratch/envelope/$tag.csv" "envelope/$tag.csv"
  done
 done
done

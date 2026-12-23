#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p scratch/verdict
c++ -std=c++20 -Wall -Wextra -O3 verdict/inspect.cc -lz -o scratch/verdict/inspect
for j in 0 1 2;do
  scratch/verdict/inspect scratch/traces/cbp/fp_1_${j}.gz fp_1_$j >scratch/verdict/rows$j.csv 2>scratch/verdict/rows$j.txt
  cat scratch/verdict/rows$j.txt
done

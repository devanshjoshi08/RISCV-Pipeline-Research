#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
out=$1
src=$2
mkdir "$out"
c++ -std=c++17 -O3 -Wall -Wextra -Werror check.cpp -o "$out/check"
"$out/check" 0 "$src"/trace0/*.br "$src"/exttrace/*.br "$src"/trace-unseen/*.br > "$out/rv.csv"
"$out/check" 400000 "$src"/cbp-traces/*.br > "$out/arm.csv"
for dataset in spec late; do
    "$out/check" 500000 "$src"/"$dataset"branches/*.br > "$out/$dataset.csv"
done

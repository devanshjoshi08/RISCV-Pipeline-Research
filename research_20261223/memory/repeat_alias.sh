#!/bin/sh
set -eu
cd "$(dirname "$0")"
dir=$(mktemp -d .build/alias-run.XXXXXXXX)
echo "Fresh timing output in $dir"
for name in panel dot cold
do
 c++ -std=c++20 -O3 -Wall -Wextra -Wpedantic "alias/$name.cpp" -o "$dir/$name"
done
set -- 1:128:2:0 8:128:2:1 32:128:2:0 32:128:2:11 32:128:2:126 32:8:2:0 32:1:2:0 32:64:32:0 32:128:64:1
READONLY=1 REPEAT=7 SCALE=2 SEED=71 "$dir/panel" "$@" > "$dir/control.csv"
SCRAMBLE=1 READONLY=1 REPEAT=7 SCALE=2 SEED=111 "$dir/panel" "$@" > "$dir/shuffle.csv"
READONLY=1 REPEAT=5 SEED=399 "$dir/dot" 32:128:2:0 8:128:2:1 32:8:2:0 32:128:64:1 > "$dir/dot.csv"
READONLY=1 REPEAT=7 SEED=571 "$dir/cold" 32:8:2:0 32:128:2:0 8:128:2:1 32:128:64:1 > "$dir/cold.csv"
python3 -B alias/ratios.py "$dir/control.csv" "$dir/shuffle.csv"
python3 -B alias/dot_score.py "$dir/dot.csv"
python3 -B alias/cold_score.py "$dir/cold.csv"

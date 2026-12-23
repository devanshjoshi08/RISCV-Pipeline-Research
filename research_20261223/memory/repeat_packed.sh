#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d .build/packed-run.XXXXXXXX)
echo "Fresh data in $out"
for name in index pivot
do
 c++ -std=c++20 -O3 -Wall -Wextra -Wpedantic "cohere/$name.cpp" -o "$out/$name"
 otool -tvV "$out/$name" > "$out/$name.asm"
done
REPEAT=5 COUNT=16384 "$out/index" 8 256 1024 4096 > "$out/half.index.csv"
"$out/pivot" 256 1024 > "$out/half.pivot.csv"
python3 -B cohere/index_score.py "$out/half.index.csv"
python3 -B cohere/pivot_score.py "$out/half.pivot.csv"

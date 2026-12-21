#!/bin/sh
# Supply a new scratch directory. Compare all generated tables byte for byte.
set -eu
out=${1:?Pass a new absolute scratch directory}
mkdir "$out"
out=$(cd "$out" && pwd)
cd "$(dirname "$0")"
cc=${CXX:-c++}
python3 -B ../../e28/generate.py "$out/capacity.hpp"
"$cc" -std=c++17 -O3 -Werror -Wall -Wextra -I"$out" sweep.cpp -o "$out/sweep"
"$cc" -std=c++17 -O3 -Werror -Wall -Wextra -I"$out" collision.cpp -o "$out/collision"
"$cc" -std=c++17 -O3 -Werror -I"$out" ../../e28/study.cpp -o "$out/e28"
"$out/sweep" > "$out/sweep.csv"
"$out/collision" > "$out/collision.csv"
python3 -B check.py "$out/sweep.csv" --e28 "$out/e28"
for file in sweep summary collision; do
    cmp "$file.csv" "$out/$file.csv"
done

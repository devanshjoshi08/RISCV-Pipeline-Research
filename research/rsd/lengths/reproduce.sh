#!/bin/sh
# Pass the root of the four pre-existing trace directories, then the unseen
# RV32 image directory. Use an empty third directory for generated files.
set -eu
cd "$(dirname "$0")"
src=${1:?supply absolute path of trace directory}
new=${2:?supply absolute path of unseen image directory}
work=${3:?supply absolute path of scratch directory}
py=${PYTHON:-python3}
mkdir -p "$work"
test ! -e "$work/new"
export PYTHONDONTWRITEBYTECODE=1
"$py" -B ../e18/trace.py "$work/new" "$new" "$new/branches.csv" >"$work/trace.log"
"$py" -B generate.py "$work/variable.hpp"
"${CXX:-c++}" -Wall -Wextra -Werror -std=c++17 -O3 -I"$work" screen.cpp -o "$work/screen"
"$work/screen" 0 "$src"/trace0/*.br "$src"/exttrace/*.br >"$work/rvdev.csv"
"$work/screen" 400000 "$src"/cbp-traces/*.br >"$work/cbp.csv"
"$work/screen" 0 "$work"/new/*.br >"$work/rvnew.csv"
"$work/screen" 500000 "$src"/specbranches/*.br >"$work/spec.csv"
"${CXX:-c++}" -Wall -Wextra -Werror -std=c++17 -O3 allocator.cpp -o "$work/allocator"
"$work/allocator" 0 "$src"/trace0/*.br "$src"/exttrace/*.br >"$work/allocator-rvdev.csv"
"$work/allocator" 400000 "$src"/cbp-traces/*.br >"$work/allocator-cbp.csv"
"$work/allocator" 0 "$work"/new/*.br >"$work/allocator-rvnew.csv"
"$work/allocator" 500000 "$src"/specbranches/*.br >"$work/allocator-spec.csv"
"$py" -B score.py "$src" "$work"
for file in inputs.csv counts.csv primary.csv summary.csv allocator.csv allocator-summary.csv; do
    cmp "$file" "$work/$file"
done
echo "All schedules, input digests, counters and summaries match."

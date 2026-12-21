#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$1
src=$2
new=$3
mkdir "$tmp"
c++ -std=c++17 -O3 -Wall -Wextra -Werror test.cpp -o "$tmp/test"
"$tmp/test" 0 "$src"/trace0/*.br "$src"/exttrace/*.br "$src"/trace-unseen/*.br > "$tmp/rv.csv"
"$tmp/test" 500000 "$new"/*.br > "$tmp/x86.csv"
python3 -B decode.py "$tmp"
"$tmp/test" 0 "$tmp"/*.br > "$tmp/new.csv"

#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
dir=$1
src=$2
x86=$3
rv=$4
python3 -B build.py "$dir" "${5:-parity}"
"$dir/collision" > "$dir/collision.csv"
"$dir/sweep" > "$dir/sweep.csv"
"$dir/test" 0 "$src"/trace0/*.br "$src"/exttrace/*.br "$src"/trace-unseen/*.br > "$dir/rv.csv"
"$dir/test" 0 "$rv"/*.br > "$dir/new.csv"
"$dir/test" 500000 "$x86"/*.br > "$dir/x86.csv"

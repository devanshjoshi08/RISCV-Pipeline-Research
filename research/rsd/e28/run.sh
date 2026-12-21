#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
w=$1
python3 -B generate.py "$w/capacity.hpp"
c++ -Werror -O3 -std=c++17 -I"$w" study.cpp -o "$w/capacity"
"$w/capacity" 0 "$w"/trace0/*.br "$w"/exttrace/*.br "$w"/trace-unseen/*.br > "$w/rv-cap.csv"
"$w/capacity" 500000 "$w"/specbranches/*.br > "$w/spec-cap.csv"
"$w/capacity" 500000 "$w"/latebranches/*.br > "$w/late-cap.csv"

#!/bin/sh
set -eu
cd "$(dirname "$0")"
clang++ -std=c++20 -O3 -dynamiclib marginal.cc -o marginal.tmp
sh runner.sh joint.py 512 6 0567 4 8 > joint.csv
python3 joint_summary.py joint.csv > joint.txt

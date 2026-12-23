#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c screen.sha256
c++ -std=c++20 -O3 -mcpu=native -Wall -Wextra screen.cpp -o screen.tmp
./screen.tmp 192 65536 11 281913 > large.csv
./screen.tmp 4 16384 11 728132 > small.csv
python3 screen.py large.csv small.csv > summary.txt

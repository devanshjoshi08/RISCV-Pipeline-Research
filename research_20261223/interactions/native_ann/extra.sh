#!/bin/sh
set -eu
cd "$(dirname "$0")"
sed -e 's/offset+=128/offset+=64/' search.cpp > as64.tmp.cc
c++ -std=c++20 -O3 -mcpu=native as64.tmp.cc -o search64.tmp
./search64.tmp 128 17 < sift.tmp > s64.csv
./search64.tmp 784 17 < fashion.tmp > f64.csv
python3 stats.py s64.csv f64.csv > hints64.txt

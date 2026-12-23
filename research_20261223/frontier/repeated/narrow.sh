#!/bin/sh
set -eu
mkdir -p work
c++ -std=c++20 -fobjc-arc -O3 -framework Foundation -framework Metal narrow.mm -o work/narrow
work/narrow 8 > narrow.tmp
mv narrow.tmp narrow.csv

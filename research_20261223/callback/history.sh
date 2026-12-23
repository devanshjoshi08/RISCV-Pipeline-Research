#!/bin/sh
set -eu
cd "$(dirname "$0")"
S=../scratch/callback
mkdir -p "$S"
CXX=${CXX:-clang++}
"$CXX" -std=c++20 -O3 -mcpu=native caller.cc services.cc history.cc -o "$S/history"
otool -tvV "$S/history" > "$S/history.s"
"$S/history" 54781 > history0.csv
"$S/history" 83902 > history1.csv

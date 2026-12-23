#!/bin/sh
set -eu
cd "$(dirname "$0")"
clang++ -std=c++20 -O3 -dynamiclib marginal.cc -o marginal.tmp
clang++ -std=c++20 -O3 -dynamiclib ferrers.cc -o ferrers.tmp
sh cpu.sh ferrers.py
sh cpu.sh marginal.py

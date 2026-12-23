#!/bin/sh
set -eu
cd "$(dirname "$0")"
c++ -std=c++20 -O3 -mcpu=native -Wall -Wextra search.cpp -o search.tmp

#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p scratch/hinge
"${CXX:-clang++}" -std=c++20 -O3 -mcpu=native -Wall -Wextra -Werror "hinge/$1.cc" -o "scratch/hinge/$1"

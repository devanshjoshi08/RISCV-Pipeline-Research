#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p scratch/parler
for f in "$@";do
    "${CXX:-clang++}" -std=c++20 -O3 -Wall -Wextra -Werror -ffp-contract=off "transfer/$f.cc" -framework Accelerate -o "scratch/parler/$f"
done

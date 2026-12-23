#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p scratch/sweeps
"${CXX:-clang++}" -O3 -Wall -Wextra -Werror -Wno-sign-compare -ffp-contract=off -std=c++20 sweeps/run.cc -framework Accelerate -o scratch/sweeps/test

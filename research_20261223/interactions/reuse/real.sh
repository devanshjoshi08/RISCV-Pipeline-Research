#!/bin/sh
set -eu
cd "$(dirname "$0")"
sed '/^int main(/,$d' ../../cohort/repair.cc > repair_prelude.tmp
clang++ -O3 -std=c++20 -ffp-contract=off -Wall -Wextra -Wno-sign-compare -Werror -I../../cohort real.cc -framework Accelerate -o real.tmp
(cd ../../frontier/music && VECLIB_MAXIMUM_THREADS=1 ../../interactions/reuse/real.tmp 6 0 41177 8192 5) > real.csv

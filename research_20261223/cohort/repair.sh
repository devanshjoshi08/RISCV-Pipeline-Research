#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p scratch/cohort
"${CXX:-clang++}" -O3 -std=c++20 -ffp-contract=off -Wall -Wextra -Wno-sign-compare -Werror cohort/repair.cc -framework Accelerate -o scratch/cohort/repair
export VECLIB_MAXIMUM_THREADS=1
cd frontier/music
for spec in '6 0 22553 r6a' '6 0 355912 r6b' '8 0 91471 r8a' '4 0 527531 r4a' '6 50 734751 r6t' '8 50 9631 r8t';do
    set -- $spec
    ../../scratch/cohort/repair "$1" "$2" "$3" 256 >"../../scratch/cohort/$4.csv"
    cmp "../../scratch/cohort/$4.csv" "../../cohort/$4.csv"
done
cd ../..
python3 -B cohort/repair.py

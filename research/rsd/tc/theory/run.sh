#!/bin/sh
set -eu
cd "$(dirname "$0")"
t="$(mktemp -d "${TMPDIR:-/tmp}/theory-check.XXXXXXXX")"
trap 'rm -rf "$t"' EXIT
export TMPDIR="$t"
shasum -a 256 ../../e23/phase.hpp ../../synthesis/phase.svh ../run/union.svh \
    union.hpp oneshot.hpp classes.py verify.cpp verify_oneshot.cpp invariant.sv sat.sh run.sh
python3 -V
python3 -B classes.py
"${CXX:-c++}" --version | head -1
for test in verify verify_oneshot; do
    "${CXX:-c++}" -std=c++17 -O3 -Wall -Wextra -Werror "$test.cpp" -o "$t/$test"
    "$t/$test"
done
./sat.sh

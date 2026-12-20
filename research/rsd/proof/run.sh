#!/bin/sh
set -eu
cd "$(dirname "$0")"
scratch="$(mktemp -d "$PWD"/.cpp.XXXXXX)"
trap 'rm -rf "$scratch"' EXIT HUP INT TERM
shasum -a 256 ../e23/phase.hpp ../synthesis/phase.svh exhaust.cpp invariant.sv
"${CXX:-c++}" --version | head -1
TMPDIR="$scratch" "${CXX:-c++}" -std=c++17 -O3 -Wall -Wextra -Werror exhaust.cpp -o "$scratch"/exhaust
"$scratch"/exhaust
"${YOSYS:-yosys}" -V
./sat.sh

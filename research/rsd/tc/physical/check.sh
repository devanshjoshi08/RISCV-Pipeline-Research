#!/usr/bin/env bash
set -euo pipefail
d=$1
case $d in
  raw_serial) period=0 ;;
  phase_split) period=2 ;;
  phase12) period=12 ;;
  *) exit 2 ;;
esac
case ${2:-mapped} in
    global) netlist=("$d/global.v") ;;
    mapped) netlist=(top.v glue.v "$d.v" table_fixed.v) ;;
    final) netlist=("$d/final.v") ;;
    *) exit 2 ;;
esac
c++ -O2 -std=c++17 vectors.cpp -o "$d/vectors"
"$d/vectors" "$period" > "$d/vectors.txt"
iverilog -g2012 -s test -o "$d/test" check.sv "${netlist[@]}" cells.v
(cd "$d"; vvp ./test)

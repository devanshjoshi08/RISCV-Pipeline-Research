#!/bin/bash
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -f "$out/test"; rmdir "$out"' EXIT
iverilog -g2012 -s TestRecent -o "$out/test" recent.sv test.sv
vvp "$out/test"

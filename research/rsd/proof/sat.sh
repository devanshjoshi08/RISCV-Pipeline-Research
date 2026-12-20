#!/bin/sh
# Use either native yosys or a configured YOSYS binary with SAT support.
set -eu
cd "$(dirname "$0")"
scratch="$(mktemp -d "$PWD"/.sat.XXXXXX)"
trap 'rm -rf "$scratch"' EXIT HUP INT TERM
cp ../synthesis/phase.svh invariant.sv "$scratch"/
cd "$scratch"
for test in invariant mutate; do
    case "$test" in
        invariant) def=; verify=-verify; result='SUCCESS!' ;;
        mutate) def=-DMUTATE; verify=-falsify; result='FAIL!' ;;
    esac
    echo "$test"
    if ! "${YOSYS:-yosys}" -Q -T -p "read_verilog -sv $def invariant.sv; prep -top invariant -flatten; opt; sat $verify -prove bad 0 -show past,y,h,actual,expected" > "$test.log" 2>&1; then
        tail -35 "$test.log"
        exit 1
    fi
    grep -E 'Solving problem|SAT proof finished|^  \\(past|y|actual|expected|h) ' "$test.log"
    grep -q "$result" "$test.log"
done

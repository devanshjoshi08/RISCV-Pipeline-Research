#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d .build/symbol.XXXXXX)
python3 -B symbols/build.py
python3 -B run.py --stage first --exe symbol 200000 1200000 5 4095 > "$out/symbol.5.csv"
python3 -B run.py --stage fresh,adj --exe symbol 200000 1200000 5 3939 > "$out/symbol.5.hold.csv"
python3 -B run.py --stage first --exe symbol 200000 1200000 1 3939 > "$out/symbol.1.csv"
python3 -B symbols/sites.py > "$out/symbol.site.txt"
python3 -B symbols/guards.py > "$out/symbol.guards.csv"
python3 -B symbols/x86.py first 200000 1200000 64 127 > "$out/xsymbol.6.csv"
python3 -B symbols/x86.py phase2 200000 1200000 64 127 > "$out/xsymbol.6h.csv"
for f in "$out"/*; do cmp "data/$(basename "$f")" "$f"; done

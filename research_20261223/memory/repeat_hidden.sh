#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d .build/hidden.XXXXXX)
python3 -B symbols/hidden.py "$out" 2> "$out/hidden.err.csv"
USER_ONLY=1 python3 -B symbols/hidden.py "$out" 2> "$out/user.err.csv"
REDIRECT=1 python3 -B symbols/hidden.py "$out" 2> "$out/redirect.err.csv"
python3 -B symbols/cas.py > "$out/symbol.cas.csv"
SPLIT=1 python3 -B symbols/cas.py infra_1_0 infra_2_0 infra_6_0 > "$out/cas.split.csv"
for f in "$out"/*;do cmp "data/$(basename "$f")" "$f";done

#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p .build
out=$(mktemp -d .build/stream.XXXXXX)
echo "Fresh measurements in $out"
python3 -B wait/replay.py build
otool -tvV .build/caller_replay | awk '/^_/{t=/^__Z(6invoke|7generic)/}t' > "$out/replay.asm"
python3 -B wait/replay.py "$out" data/m5_callerfields.csv 388720 1187 881262 776239 70035

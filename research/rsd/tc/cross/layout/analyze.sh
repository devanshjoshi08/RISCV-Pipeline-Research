#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
export STAGE=${1:?global or final}
for CORNER in typical fast slow; do
    export CORNER
    f="${STAGE}_$CORNER.log"
    "$OPENROAD" -no_init -threads 1 -exit "$src/sta.tcl" > "$f" 2>&1 || { tail -25 "$f"; exit 1; }
    grep -q ^END_RULES "$f"
done

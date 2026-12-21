#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
for stage in place route; do
    "$OPENROAD" -no_init -threads 1 -exit "$src/$stage.tcl" > "$stage.log" 2>&1 || { tail -35 "$stage.log"; exit 1; }
done

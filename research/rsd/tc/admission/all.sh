#!/bin/bash
# Rebuild in the scratch directory used by ../run/build.sh and ../in_core/prepare.py.
set -euo pipefail
cd "$(dirname "$0")"
[ "$#" -eq 7 ]
bash build.sh "$1"
bash grid.sh "${@:1:6}"
bash extra.sh "${@:1:6}"
bash grid.sh "$@"
bash extra.sh "$@"
for label in development back transfer transfer_back;do
    python3 -B audit.py "$label" "$1" | cmp "$label.csv" -
done

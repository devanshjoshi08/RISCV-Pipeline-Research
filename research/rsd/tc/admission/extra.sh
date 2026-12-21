#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp patch.py fallback.py "$tmp/"
# Reuse the identical setup and walker. No rerun of the off arms.
if [ "$#" -eq 6 ]; then
    sed -e 's|cd "$(dirname "$0")"|:|' -e 's|art=$PWD|art=$(dirname "$0")|' -e 's/admission2/backstop/g' -e 's/EXIT_TRAIN/EXIT_FALLBACK/g' -e 's/patch.py/fallback.py/g' build.sh >"$tmp/build.sh"
    bash "$tmp/build.sh" "$1"
fi
sed -e 's|cd "$(dirname "$0")"|:|' -e 's/admission2/backstop/g' -e 's/EXIT_TRAIN/EXIT_FALLBACK/g' -e 's/train_/fallback_/g' -e '/run 0 /d' grid.sh >"$tmp/grid.sh"
bash "$tmp/grid.sh" "$@"

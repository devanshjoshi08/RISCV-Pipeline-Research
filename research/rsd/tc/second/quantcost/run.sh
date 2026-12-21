#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
soom=$(cd "${1:?provide pinned SoomRV}" && pwd)
py=${PYTHON:-python3.12}
test ! -e slice
"$py" -B "$src/build.py" "$soom"
"$py" -B "$src/prove.py"
"$py" -B "$src/patch_miter.py"
"$py" -B "$src/report.py" --generate
for f in cost.csv paths.csv summary.csv masks.csv digests.txt; do
    cmp "$src/$f" "$f"
done

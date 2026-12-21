#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
soom=$(cd "${1:?provide pinned SoomRV}" && pwd)
py=${PYTHON:-python3.12}
test ! -e slice
"$py" -B "$src/flow.py" "$soom"
"$py" -B "$src/verify.py" --generate
for f in cost.csv paths.csv summary.csv digests.txt family.csv repair.csv; do
    cmp "$src/$f" "$f"
done

#!/usr/bin/env bash
# Working directory is a fresh scratch folder. Optionally preseed cells.lib and cells.lef.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
soom=$(cd "${1:?provide clean SoomRV checkout}" && pwd)
py=${PYTHON:-python3.12}
test ! -e map.log
"$py" -B "$src/measure.py" "$soom"
"$py" -B "$src/prove.py"
bash "$src/compare.sh"
"$py" -B "$src/report.py"
"$py" -B "$src/verify.py" "$PWD"

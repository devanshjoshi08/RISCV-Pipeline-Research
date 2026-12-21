#!/bin/bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
soom=$(cd "${1:?pinned checkout}" && pwd)
base=$(cd "${2:?prepared layout scratch}" && pwd)
export OPENROAD=${OPENROAD:-$base/openroad} RAYON_NUM_THREADS=1 OMP_NUM_THREADS=1 XDG_CACHE_HOME="$PWD/cache" PYTHONDONTWRITEBYTECODE=1
mkdir wd mapped cache
ln -s "$base/tech" tech
HOME="$PWD/wd" "$OPENROAD" -version | grep e1af4a192d
"${YOSYS:-yowasp-yosys}" -V | grep 'Yosys 0.72 (git sha1 fef57373c'
(cd tech; shasum -a 256 -c "$src/../../physical/technology.sha256")
cd mapped
cp "$base/mapped/cells."{lib,lef} .
"${PYTHON:-python3.12}" -B "$src/map.py" "$soom"
cmp cells.v ../tech/cells.v
cmp cells.lib ../tech/cells.lib
"${PYTHON:-python3.12}" -B "$src/patchsat.py"

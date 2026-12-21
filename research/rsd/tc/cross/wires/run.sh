#!/bin/bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
layout=$src/../layout
base=$(cd "${1:?prepared layout scratch}" && pwd)
root=$PWD
export OPENROAD=${OPENROAD:-$base/openroad} RAYON_NUM_THREADS=1 OMP_NUM_THREADS=1 XDG_CACHE_HOME="$PWD/cache" PYTHONDONTWRITEBYTECODE=1
py=${PYTHON:-python3.12}
one() (
  seed=$1
  mkdir "seed$seed"
  cd "seed$seed"
  ln -s ../tech tech
  "$py" -B "$src/assemble.py" "$root/mapped" "$seed"
  cd tag
  export HOME="$root/wd"
  bash "$layout/flow.sh"
  "$OPENROAD" -no_init -threads 1 -exit "$layout/connect.tcl" > connect.log 2>&1
  bash "$layout/analyze.sh" final
  "$py" -B "$src/proof.py"
  bash "$layout/analyze.sh" global
)
one 314 & p=$!
one 315
wait "$p"
one 316
"$py" -B "$src/check.py" --scratch "$root"

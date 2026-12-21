#!/usr/bin/env bash
# Run after prepare.sh in the same scratch directory.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
root=$PWD
py=${PYTHON:-python3.12}
export OPENROAD=${OPENROAD:-$PWD/openroad}
export PYTHONDONTWRITEBYTECODE=1 XDG_CACHE_HOME="$PWD/cache" RAYON_NUM_THREADS=1
for seed in 314 315 316; do
  mkdir "seed$seed"
  cd "seed$seed"
  ln -s ../tech tech
  "$py" -B "$src/slice.py" "$root/mapped" "$seed" raw literal window
  for arm in raw literal window; do
    cd "$arm"
    HOME="$root/wd" bash "$src/flow.sh"
    HOME="$root/wd" "$OPENROAD" -no_init -threads 1 -exit "$src/connect.tcl" > connect.log 2>&1
    HOME="$root/wd" bash "$src/analyze.sh" final
    "$py" -B "$src/proof.py"
    HOME="$root/wd" bash "$src/analyze.sh" global
    cmp ../raw/pins.tcl pins.tcl
    cd ..
  done
  cd ..
done
"$py" -B "$src/audit.py" --scratch "$root"

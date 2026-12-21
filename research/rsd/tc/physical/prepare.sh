#!/usr/bin/env bash
# Run in a fresh scratch directory. Optionally accept the prior synthesis/rebuild.sh full/ directory.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
syn=$src/../../synthesis
py=${PYTHON:-python3.12}
export XDG_CACHE_HOME="$PWD/cache" TMPDIR="$PWD/tmp" UV_CACHE_DIR="$PWD/cache/uv"
export YOWASP_CACHE_DIR="$PWD/cache/yowasp" RAYON_NUM_THREADS=1
mkdir -p "$TMPDIR"
if [[ -z "${YOSYS:-}" ]]; then
  uv pip install --python "$py" --target "$PWD/tools" click==8.5.1 platformdirs==4.16.0 \
    wasmtime==47.0.1 yowasp-runtime==1.96 yowasp-yosys==0.72.0.0.post1310
  export PYTHONPATH="$PWD/tools" YOSYS="$PWD/tools/bin/yowasp-yosys"
fi
"$YOSYS" -V
if [[ $# -eq 0 ]]; then
  "$py" -B "$syn/shell.py" "$PWD/full"
  "$py" -B "$syn/repair.py" "$PWD/full"
  set -- "$PWD/full"
fi
cp "$1"/{table_fixed.v,raw_serial.v,phase_split.v,phase.svh,ahead.sv,advance.svh,cells.lib,cells.v,constraints,tage.hpp} .
cp "$src"/{*.tcl,*.ys,top.v,glue.sv,vectors.cpp,check.sv,check.sh,describe.py,verify_libs.py} "$src"/../run/split12.sv .
sed 's/30,22,2,/30,22,12,/g' "$syn"/shell.sv > shell12.sv
base=https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/bf9f1d2b54e0a34cd87dc9c09b47aa2719a8d15b/flow/platforms/nangate45
for f in make_tracks.tcl setRC.tcl global_connect.tcl grid_strategy-M1-M4-M7.tcl fastroute.tcl rcx_patterns.rules lef/NangateOpenCellLibrary.tech.lef; do
  curl -fsSL --retry 3 "$base/$f" -o "${f##*/}"
done
curl -fsSL --retry 3 "$base/lef/NangateOpenCellLibrary.macro.mod.lef" -o mod.lef
base=https://raw.githubusercontent.com/SanidhyaSaxena21/8-point-FFT-Accelerator/f934f7fd3653c336041d80573d2cfaa0c94984c9
for lib in typical slow fast; do
  curl -fsSL --retry 3 "$base/NangateOpenCellLibrary_$lib.lib" -o "$lib.lib"
done
shasum -a 256 -c "$src/technology.sha256"
"$py" -B verify_libs.py > libs.log
"$YOSYS" -Q -s glue.ys > glue.log
"$YOSYS" -Q -s phase12.ys > phase12.log
shasum -a 256 -c "$src/netlists.sha256"
"$py" -B describe.py

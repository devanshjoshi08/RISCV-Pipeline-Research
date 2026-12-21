#!/usr/bin/env bash
# Run from fresh scratch on Apple Silicon, with yowasp-yosys 0.72 available.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
phy=$src/../../physical
py=${PYTHON:-python3.12}
soom=$(cd "${1:?source checkout of SoomRV}" && pwd)
mkdir wd tech mapped cache
if [[ -z "${OPENROAD:-}" ]]; then
  [[ $(uname -m) == arm64 && $(uname -s) == Darwin ]]
  wheel=lln_openroad-26.4.post5-cp310-abi3-macosx_15_0_arm64.whl
  curl -fsSL --retry 2 "https://github.com/librelane/openroad-wheels/releases/download/vv26.4.post5/$wheel" -o tool.whl ||
    curl -fsSL --retry 2 "https://files.pythonhosted.org/packages/e7/db/ddec8224da32ce659c1bc86ee5bb492d315caea8755f07300f3fb1c695cc/$wheel" -o tool.whl
  echo 'be4684b7231b9b93da74c26c513ca1502bf37feb93b56f423024e1d8be6dbb71  tool.whl' | shasum -a 256 -c -
  unzip -p tool.whl openroad_bin/openroad.gz | gzip -d > openroad
  echo '9c30e282e4b4779da4a76096de696c248b0471f6f4e1dfa1ba0cc31d5a58ee02  openroad' | shasum -a 256 -c -
  chmod 755 openroad
  OPENROAD=$PWD/openroad
fi
HOME="$PWD/wd" "$OPENROAD" -version | grep e1af4a192d
export PYTHONDONTWRITEBYTECODE=1 XDG_CACHE_HOME="$PWD/cache" RAYON_NUM_THREADS=1
"${YOSYS:-yowasp-yosys}" -V | grep 'Yosys 0.72 (git sha1 fef57373c'
(cd mapped && "$py" -B "$src/maps.py" "$soom")
cp mapped/cells.{v,lib} tech/
cd tech
base=https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/bf9f1d2b54e0a34cd87dc9c09b47aa2719a8d15b/flow/platforms/nangate45
for f in make_tracks.tcl setRC.tcl global_connect.tcl grid_strategy-M1-M4-M7.tcl fastroute.tcl rcx_patterns.rules lef/NangateOpenCellLibrary.tech.lef; do
  curl -fsSL --retry 3 "$base/$f" -o "${f##*/}"
done
curl -fsSL --retry 3 "$base/lef/NangateOpenCellLibrary.macro.mod.lef" -o mod.lef
base=https://raw.githubusercontent.com/SanidhyaSaxena21/8-point-FFT-Accelerator/f934f7fd3653c336041d80573d2cfaa0c94984c9
for lib in typical slow fast; do
  curl -fsSL --retry 3 "$base/NangateOpenCellLibrary_$lib.lib" -o "$lib.lib"
done
shasum -a 256 -c "$phy/technology.sha256"
"$py" -B "$phy/verify_libs.py"

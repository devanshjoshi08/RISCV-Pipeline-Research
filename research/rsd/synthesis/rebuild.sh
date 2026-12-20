#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root=$(mktemp -d /tmp/rsd-synthesis-XXXXXXXX)
echo "Scratch files remain under $root"
export XDG_CACHE_HOME="$root/cache" TMPDIR="$root/tmp" UV_CACHE_DIR="$root/cache/uv"
export YOWASP_CACHE_DIR="$root/cache/yowasp" RAYON_NUM_THREADS=2
mkdir -p "$TMPDIR"
py=${PYTHON:-python3.12}
uv pip install --python "$py" --target "$root/tools" \
    click==8.5.1 platformdirs==4.16.0 wasmtime==47.0.1 \
    yowasp-runtime==1.96 yowasp-yosys==0.72.0.0.post1310
export PYTHONPATH="$root/tools" YOSYS="$root/tools/bin/yowasp-yosys"
"$YOSYS" -V
"$py" -B run.py "$root/sweep"
"$py" -B audit.py "$root/sweep"
for f in mapping.csv evidence.txt paths.csv; do cmp "$f" "$root/sweep/$f"; done
echo 'Reproduced all E22 mapping and verification outputs.'
bash check_phase.sh
mkdir "$root/ahead"
cp "$root/sweep/cells.lib" "$root/sweep/cells.lef" "$root/ahead/"
"$py" -B lookahead.py "$root/ahead"
"$py" -B timing.py "$root/ahead"
for f in ahead.csv proofs.txt timing.csv; do cmp "$f" "$root/ahead/$f"; done
echo 'Reproduced all E22 and E23 lookahead outputs.'
"$py" -B fast30.py "$root/ahead"
for f in fast30.csv fast30.txt; do cmp "$f" "$root/ahead/$f"; done
mkdir "$root/full"
cp "$root/sweep/cells.lib" "$root/sweep/cells.lef" "$root/full/"
"$py" -B shell.py "$root/full"
"$py" -B whole.py "$root/full"
"$py" -B repair.py "$root/full"
"$py" -B whole.py "$root/full" --fixed
"$py" -B system_check.py "$root/full"
for f in whole.csv whole_paths.csv whole_unrepaired.csv whole_paths_unrepaired.csv resize.csv full_evidence.txt; do
    cmp "$f" "$root/full/$f"
done
echo 'Reproduced the direct-candidate and shared E24 table results.'

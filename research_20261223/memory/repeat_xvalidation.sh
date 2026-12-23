#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset LEGACY_POP
make .build/xvalidate .build/xedge
out=$(mktemp -d .build/xreplay.XXXXXX)
trap 'rm -rf "$out"' EXIT
if ! PYTHONPATH=.build/xpkgs python3.12 -B -c 'import capstone,unicorn,zstandard,elftools' >/dev/null 2>&1; then
  TMPDIR="$PWD/$out" python3.12 -m pip --disable-pip-version-check install --no-cache-dir --no-compile --only-binary=:all: --target .build/xpkgs -r xpackages.txt
fi
export PYTHONPATH=.build/xpkgs
sh compile_kernels.sh "$out/base"
sh compile_kernels.sh "$out/edge"
python3.12 -B xtrace.py "$out/base" > "$out/xsummary.csv"
python3.12 -B xtrace.py "$out/edge" edge > "$out/xedge2_summary.csv"
python3 -B runxvalidate.py "$out/base" > "$out/xvalidate.csv"
python3 -B runxedge.py "$out/edge" > "$out/xedge2.csv"
for name in xsummary xvalidate xedge2_summary xedge2; do cmp "data/$name.csv" "$out/$name.csv"; done
grep -v byteorder_single "$out/xedge2.csv" | cmp - data/xedge.csv
grep -v byteorder_single "$out/xedge2_summary.csv" | cmp - data/xedge_summary.csv
python3 -B rollxvalidate.py "$out/xvalidate.csv"
make .build/xcover
sh compile_kernels.sh "$out/collide"
python3.12 -B xtrace.py "$out/collide" collision > "$out/xcollide2.csv"
SP_ENGINE=1 WA_CACHE=2 python3 -B runxcover.py "$out/base" "$out/collide" > "$out/xcover2.csv"
for item in xcover xcollide; do
  cmp "$out/${item}2.csv" "data/${item}2.csv"
  grep -v _split "$out/${item}2.csv" | cmp - "data/$item.csv"
done
make .build/xfuse
SP_ENGINE=1 WA_CACHE=2 python3 -B runxfuse.py "$out/base" "$out/collide" > "$out/xfuse.csv"
cmp "$out/xfuse.csv" data/xfuse.csv
make .build/xrestrict
sh compile_kernels.sh "$out/fused"
python3.12 -B xtrace.py "$out/fused" fuse > "$out/xfusedhigh.csv"
SP_ENGINE=1 WA_CACHE=2 python3 -B runxrestrict.py "$out/base" "$out/collide" "$out/fused" > "$out/xrestricthigh.csv"
cp "$out/fused/fusedbase.o" "$out/fused/fused.o"
python3.12 -B xtrace.py "$out/fused" fuse > "$out/xfused.csv"
SP_ENGINE=1 WA_CACHE=2 python3 -B runxrestrict.py "$out/base" "$out/collide" "$out/fused" > "$out/xrestrict.csv"
for item in xfused xfusedhigh xrestrict xrestricthigh; do cmp "$out/$item.csv" "data/$item.csv"; done

#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
art=$PWD
work=$(mktemp -d "${TMPDIR:-/tmp}/history-probe.XXXXXXXX")
echo "New build and logs will remain in $work"
git init -q "$work/src"
rev=3ac575a1b997d826173ef9e7c890a5a1a1a94f32
git -C "$work/src" fetch -q --depth=1 https://github.com/rsd-devel/rsd.git "$rev"
git -C "$work/src" checkout -q --detach FETCH_HEAD
test "$(git -C "$work/src" rev-parse HEAD)" = "$rev"
git -C "$work/src" apply "$art/probe.patch"
(
  cd "$work/src/Processor/Src"
  mkdir -p ../Project/Verilator/obj_dir
  sed -e '/^include Makefiles\/TestCommands.inc.mk/d' -e '/^include Makefiles\/EDA.inc.mk/d' Makefile > Pilot.mk
  sed -e 's/--trace /-Wno-fatal /' Makefiles/Verilator.inc.mk > Makefiles/Verilator.inc.mk.tmp
  mv Makefiles/Verilator.inc.mk.tmp Makefiles/Verilator.inc.mk
  make -f Pilot.mk -j"${JOBS:-6}" sim/build > "$work/build.log" 2>&1 || { tail -30 "$work/build.log"; exit 1; }
)
for reps in 8 24; do
    python3 check.py "$work/src" "$work/r$reps" "$reps"
    "${UNICORN_PYTHON:-python3}" verify.py "$work/r$reps"
    for f in runs.csv windows.csv; do cmp "$work/r$reps/$f" "$art/r$reps/$f"; done
done
echo 'Reproduced both data sets.'
git -C "$work/src" apply "$art/memory.patch"
(
  cd "$work/src/Processor/Src"
  make -f Pilot.mk -j"${JOBS:-6}" sim/build > "$work/memory-build.log" 2>&1 || { tail -30 "$work/memory-build.log"; exit 1; }
)
python3 memory.py "$work/src" "$work/r24" "$work/md"
for f in memory.csv memory-windows.csv; do cmp "$work/md/$f" "$art/$f"; done
echo 'Reproduced all memory controls.'

#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
art=$PWD
target=$1
rev=3ac575a1b997d826173ef9e7c890a5a1a1a94f32
test ! -e "$target"
git init -q "$target"
git -C "$target" fetch -q --depth=1 "${RSD_SOURCE:-https://github.com/rsd-devel/rsd.git}" "$rev"
git -C "$target" checkout -q --detach FETCH_HEAD
test "$(git -C "$target" rev-parse HEAD)" = "$rev"
if [[ ${PLAIN:-0} == 1 ]]; then
    git -C "$target" apply "$art/redirect.patch"
else
    git -C "$target" apply "$art/../preliminary/probe.patch" "$art/../preliminary/memory.patch"
fi
cd "$target/Processor/Src"
if [[ ${PLAIN:-0} != 1 ]]; then python3 "$art/instrument.py"; fi
if [[ ${GATED:-0} == 1 ]]; then python3 "$art/gate.py" --simulation; fi
if [[ ${JUMPS:-0} == 1 ]]; then python3 "$art/jumps.py"; fi
if [[ ${LANES:-0} == 1 ]]; then python3 "$art/lanes.py"; fi
mkdir -p ../Project/Verilator/obj_dir
sed -e '/^include Makefiles\/TestCommands.inc.mk/d' -e '/^include Makefiles\/EDA.inc.mk/d' Makefile > Pilot.mk
sed 's/--trace /-Wno-fatal /' Makefiles/Verilator.inc.mk > Makefiles/Verilator.inc.mk.tmp
mv Makefiles/Verilator.inc.mk.tmp Makefiles/Verilator.inc.mk
make -f Pilot.mk -j"${JOBS:-5}" sim/build > "$target/build.log" 2>&1 || { tail -20 "$target/build.log"; exit 1; }
tail -1 "$target/build.log"

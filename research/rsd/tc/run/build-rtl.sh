#!/usr/bin/env bash
set -euo pipefail
art=$(cd "$(dirname "$0")" && pwd)
target=$1
test ! -e "$target"
git init -q "$target"
rev=3ac575a1b997d826173ef9e7c890a5a1a1a94f32
git -C "$target" fetch -q --depth=1 "${RSD_SOURCE:-https://github.com/rsd-devel/rsd.git}" "$rev"
git -C "$target" checkout -q --detach FETCH_HEAD
test "$(git -C "$target" rev-parse HEAD)" = "$rev"
git -C "$target" apply "$art/../../preliminary/probe.patch" "$art/../../preliminary/memory.patch"
cd "$target/Processor/Src"
TAG_SOURCE=tagged.svh EVENTS=0 python3 -B "$art/../../experiments/instrument.py"
python3 -B "$art/../../experiments/jumps.py"
python3 -B "$art/../../e12/patch.py"
python3 -B "$art/../../e14/patch.py"
python3 -B "$art/../../e17/patch.py"
python3 -B "$art/../../e22/patch.py"
python3 -B "$art/../../e23/patch.py"
python3 -B "$art/../../e25/patch.py"
python3 -B "$art/../../e27/patch.py"
python3 -B "$art/patch.py"
python3 -B "$art/../../e24/patch.py"
mkdir -p ../Project/Verilator/obj_dir
sed -e '/^include Makefiles\/TestCommands.inc.mk/d' -e '/^include Makefiles\/EDA.inc.mk/d' Makefile > Pilot.mk
sed 's/--trace /-Wno-fatal /' Makefiles/Verilator.inc.mk > Makefiles/Verilator.inc.mk.tmp
mv Makefiles/Verilator.inc.mk.tmp Makefiles/Verilator.inc.mk
make -f Pilot.mk -j"${JOBS:-2}" sim/build > "$target/build.log" 2>&1 || { tail -35 "$target/build.log"; exit 1; }

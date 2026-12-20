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
git -C "$target" apply "$art/../preliminary/probe.patch" "$art/../preliminary/memory.patch"
cd "$target/Processor/Src"
python3 "$art/../experiments/instrument.py"
python3 "$art/../experiments/gate.py" --simulation
python3 "$art/policies.py"
mkdir -p ../Project/Verilator/obj_dir
sed -e '/^include Makefiles\/TestCommands.inc.mk/d' -e '/^include Makefiles\/EDA.inc.mk/d' Makefile > Pilot.mk
sed 's/--trace /-Wno-fatal /' Makefiles/Verilator.inc.mk > Makefiles/Verilator.inc.mk.tmp
mv Makefiles/Verilator.inc.mk.tmp Makefiles/Verilator.inc.mk
make -f Pilot.mk -j"${JOBS:-4}" sim/build > "$target/build.log" 2>&1 || { grep '%Error' "$target/build.log" | head -15; exit 1; }
tail -1 "$target/build.log"

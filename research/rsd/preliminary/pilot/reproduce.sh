#!/usr/bin/env bash
# Build the two RSD configurations from the pinned source in a fresh directory.
set -euo pipefail
cd "$(dirname "$0")"
here=$PWD
work=$(mktemp -d "${TMPDIR:-/tmp}/rsd-pilot.XXXXXXXX")
printf 'Build and run files will remain in %s\n' "$work"
rev=3ac575a1b997d826173ef9e7c890a5a1a1a94f32
git init -q "$work/rsd"
git -C "$work/rsd" fetch -q --depth=1 https://github.com/rsd-devel/rsd.git "$rev"
git -C "$work/rsd" checkout -q --detach FETCH_HEAD
test "$(git -C "$work/rsd" rev-parse HEAD)" = "$rev"
git -C "$work/rsd" worktree add --quiet --detach "$work/six" "$rev"
git -C "$work/six" apply "$here/history6.patch"
for variant in rsd six; do
    (
        cd "$work/$variant/Processor/Src"
        mkdir -p ../Project/Verilator/obj_dir
        sed -e '/^include Makefiles\/TestCommands.inc.mk/d' -e '/^include Makefiles\/EDA.inc.mk/d' Makefile > Pilot.mk
        sed -e 's/--trace /-Wno-fatal /' Makefiles/Verilator.inc.mk > Makefiles/Verilator.inc.mk.tmp
        mv Makefiles/Verilator.inc.mk.tmp Makefiles/Verilator.inc.mk
        make -f Pilot.mk -j"${JOBS:-6}" sim/build > "$work/$variant-build.log" 2>&1 || {
            tail -30 "$work/$variant-build.log"
            exit 1
        }
        tail -1 "$work/$variant-build.log"
    )
done
python3 run.py "$work" "$work/data"
"${UNICORN_PYTHON:-python3}" verify.py "$work/data"
printf 'Results in %s/data/results.csv\n' "$work"

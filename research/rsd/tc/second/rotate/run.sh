#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
out=$1
in=$2
nine=$3
if [ "${BUILT:-0}" = 0 ]; then
mkdir "$out"
EXTRA_PATCH="$PWD/rotate/patch.py" bash core/build.sh "$out/ordinary"
EXTRA_PATCH="$PWD/rotate/with_loop.py" bash core/build.sh "$out/loops"
fi
for arm in raw joint; do
    for i in {0..8}; do
        flags=("+rotate=$i")
        if [ "$arm" = joint ]; then flags+=(+tc_short); fi
        "$out/ordinary/obj_dir/VTop" "$nine/cobs.trace" "+ROM=$nine/cobs.hex" "${flags[@]}" >"$out/cobs_${arm}_$i.log"
    done
done
for group in new9 old45;do
    b=$nine
    if [ "$group" = old45 ]; then b=$in; fi
    python3 -B core/grid.py "$out/ordinary" "$b" "$out/${group}_grid" --new-inputs --rotate 1 --jobs 6 >"$out/${group}_grid.log"
    python3 -B core/grid.py "$out/loops" "$b" "$out/${group}_guard" --new-inputs --rotate 1 --loop --full-only --jobs 6 >"$out/${group}_guard.log"
done

#!/bin/bash
set -euo pipefail
target=$1
art=$(cd "$(dirname "$0")" && pwd)
rev=e680967754fc79d727e9919011e5cdcaee2cdb25
test ! -e "$target"
git init -q "$target"
git -C "$target" fetch -q --depth 1 "${SOOM_SOURCE:-https://github.com/mathis-s/SoomRV}" "$rev"
git -C "$target" checkout -q --detach FETCH_HEAD
test "$(git -C "$target" rev-parse HEAD)" = "$rev"
cd "$target"
if [ "${RAW_ONLY:-0}" = 0 ]; then
    python3 -B "$art/../encoding/patch.py" "$target"
    python3 -B "$art/../encoding/patch_short.py" "$target"
    python3 -B "$art/control.py" "$target"
fi
python3 -B "$art/adapter.py" "$target"
if [ -n "${EXTRA_PATCH:-}" ]; then python3 -B "$EXTRA_PATCH" "$target"; fi
make -f Makefile -f Study.mk study "JOBS=${JOBS:-3}" >build.log 2>&1 || { tail -30 build.log;exit 1; }

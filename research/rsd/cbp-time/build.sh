#!/bin/bash
# Create only a new simulation directory. Preserve the original CBP tree.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
src="$1"
work="$2"
pin=607496629452740887dc1b90a46834cc90dda1e0
mkdir -p "$work"
work="$(cd "$work" && pwd)"
mkdir "$work/cbp"
git -C "$src" archive "$pin" | tar -C "$work/cbp" -xf -
cd "$work/cbp"
git apply "$here/interface.patch"
cp "$here/clocked.hpp" "$here/../compact/tage.hpp" "$here/../e23/phase.hpp" .
python3 -B - <<'PY'
import hashlib
from pathlib import Path
for name,expected in [('tage.hpp','e3819f3f77d5c0c50c8baf3490335ac5b800b74336fbcca961a53c49c58aefdc'),
                      ('phase.hpp','434d88daa872a7ef437967d3b879147faf787b3ca08f7e4b44ed906d2576a8d7')]:
    if hashlib.sha256(Path(name).read_bytes()).hexdigest()!=expected:
        raise ValueError(name)
PY
{
  printf 'CBP revision %s\n' "$pin"
  g++ --version
  c++ --version
  make -C lib -j2
  c++ -std=c++17 -O3 cond_branch_predictor_interface.cc lib/libcbp.a -lz -o cbp
} > "$work/compile.log" 2>&1

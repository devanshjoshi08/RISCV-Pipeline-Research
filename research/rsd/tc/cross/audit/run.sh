#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
src=$(cd "${1:?SoomRV checkout}/src" && pwd)
out=${2:?new scratch directory}
mkdir "$out"
cd "$out"
python3 -B - "$src" <<'PY'
from pathlib import Path
from hashlib import sha256
import sys
src=Path(sys.argv[1])
files={
    'TageTable':'863435e85c907aa599f012f9824103cb38cb1a891d69bd81aa4766e99df5a16f',
    'BranchPredictionTable':'913e4a4784d76647c042639993698762269b06f8d8b9024d01b4fbdec66bbb17',
    'TagePredictor':'13acca87d670c5efa2b2deb2d116725b2a1904375326e3afe3d22901ce9fd607',
    'Config':'1bcafabb5508fcf1600c00611a700ef294ce85f721c1914fae0d76f26fb80e7b',
    'Include':'521fa7ffb8fe67cc0070bddd14d191f1edf201933a529359de57ace5c25016f6'}
for name,digest in files.items():
    f=name+'.sv'
    b=(src/f).read_bytes()
    assert sha256(b).hexdigest()==digest,f
    if name=='TagePredictor':
        for decl in [b'integer hist_bits =', b'reg[NUM_STAGES-1:0] followingAllocAvail =', b'reg temp = 0']:
            assert b.count(decl)==1
            b=b.replace(decl,b'automatic '+decl)
        assert sha256(b).hexdigest()=='f8051e90dbe8c3c16ab19045ddcc34bff295fa18c535adc6f5a6218c92998b20'
    Path(f).write_bytes(b)
t=Path('TageTable.sv').read_text()
for old,new in [('IN_writeUpdate ||', '(IN_writeUpdate && tag[IN_writeAddr] == IN_writeTag) ||'),
                ('if (IN_writeUseful)', 'if (IN_writeUseful && tag[IN_writeAddr] == IN_writeTag)')]:
    assert t.count(old)==1
    t=t.replace(old,new)
Path('TageTableGuard.sv').write_text(t)
PY
for guard in 0 1; do
    tab=TageTable.sv
    if [ "$guard" = 1 ]; then tab=TageTableGuard.sv; fi
    verilator --binary --timing --assert --top-module Probe --Mdir "obj$guard" -j 1 \
        -DGUARD="$guard" -Wno-fatal Config.sv Include.sv BranchPredictionTable.sv "$tab" \
        TagePredictor.sv "$here/probe.sv" > "build$guard.log" 2>&1 || { cat "build$guard.log" >&2; exit 1; }
    "obj$guard/VProbe" > "run$guard.log"
    sed -n '1,/^PASS$/p' "run$guard.log"
    grep -qx PASS "run$guard.log"
done

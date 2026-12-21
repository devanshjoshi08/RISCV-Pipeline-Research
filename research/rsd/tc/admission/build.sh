#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
w=$1
test ! -e "$w/admission2"
cp -R "$w/core" "$w/admission2"
cmp ../../compact/tage.hpp "$w/admission2/Processor/Src/tage.hpp"
art=$PWD
(
    cd "$w/admission2/Processor/Src"
    python3 -B "$art/patch.py"
)
(
    cd "$w/admission2/Processor/Project/Verilator/obj_dir"
    for file in VTestMain.mk direction.d;do
        sed "s|$w/core/Processor|$w/admission2/Processor|g" "$file" >"new.$file"
        mv "new.$file" "$file"
    done
    # macOS make can treat fractional-second timestamps as identical.
    mv direction.o direction.pre.o
    mv VTestMain VTestMain.pre
    make -f VTestMain.mk -j1 VTestMain >"$w/admission2.log" 2>&1
    strings VTestMain > "$w/admission2.strings"
    grep -q 'EXIT_TRAIN' "$w/admission2.strings"
    grep -q '/admission2/Processor/Src/tage.hpp' direction.d
    grep -q '/admission2/Processor/Src/hyst.hpp' direction.d
)

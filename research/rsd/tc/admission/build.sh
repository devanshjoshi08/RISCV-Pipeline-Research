#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
w=$1
test ! -e "$w/admitted"
cp -R "$w/core" "$w/admitted"
cmp ../../compact/tage.hpp "$w/admitted/Processor/Src/tage.hpp"
art=$PWD
(
    cd "$w/admitted/Processor/Src"
    python3 -B "$art/patch.py"
)
(
    cd "$w/admitted/Processor/Project/Verilator/obj_dir"
    for file in VTestMain.mk direction.d;do
        sed "s|$w/core/Processor|$w/admitted/Processor|g" "$file" >"new.$file"
        mv "new.$file" "$file"
    done
    make -f VTestMain.mk -j1 VTestMain >"$w/admitted.log" 2>&1
    grep -q '/admitted/Processor/Src/tage.hpp' direction.d
    grep -q '/admitted/Processor/Src/hyst.hpp' direction.d
)

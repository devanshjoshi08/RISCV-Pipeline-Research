#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
w=$1
test ! -e "$w/wired"
cp -R "$w/core" "$w/wired"
cmp ../../compact/tage.hpp "$w/wired/Processor/Src/tage.hpp"
cp "$w/wire6/tage.hpp" "$w/wired/Processor/Src/"
(
    cd "$w/wired/Processor/Project/Verilator/obj_dir"
    sed "s|$w/core/Processor|$w/wired/Processor|g" VTestMain.mk >trial.mk
    # Rewrite the dependency paths only in our disposable copy.
    sed "s|$w/core/Processor|$w/wired/Processor|g" direction.d >wired.d
    mv wired.d direction.d
    touch ../../../Src/direction.cpp
    make -f trial.mk -j1 VTestMain >"$w/wired.log" 2>&1
    grep -q '/wired/Processor/Src/tage.hpp' direction.d
)
run() {
    python3 -B ../run/execute.py "$w/wired" "$w/wire_$1" "$w/null" "$w/null" "$2" --cohort extra --grid ct30,ct38 --jobs "${JOBS:-2}" | tee "$w/wire_$1.log"
}
run new "$5"
run patterns "$w/controlled2"
run eight "$4"
python3 -B ../run/execute.py "$w/wired" "$w/wire_dev" "$2" "$3" "$6" --cohort all --grid ct30,ct38 --jobs "${JOBS:-2}" |tee "$w/wire_dev.log"

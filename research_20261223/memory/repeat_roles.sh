#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset INSPECT LEGACY_POP
make .build/roles .build/roleproof .build/proofarm .build/armcheck .build/hazard .build/proofhazard .build/propagate .build/stackdiag .build/order
out=$(mktemp -d .build/rolereplay.XXXXXX)
trap 'rm -rf "$out"' EXIT
export SP_ENGINE=1 WA_CACHE=2
for name in roles roleproof hazard proofhazard order; do
   python3 -B "run$name.py" 1800000 600000 > "$out/$name.v2.csv"
done
python3 -B runproofarm.py 1800000 600000 > "$out/proofarm.cbp.csv"
INSPECT=1 python3 -B runproofarm.py 1800000 600000 >/dev/null 2>"$out/armmismatch.log"
python3 -B runarmcheck.py 1800000 600000 > "$out/armcheck.csv"
LEGACY_POP=1 python3 -B runpropagate.py 1800000 600000 > "$out/propagate.v2.csv"
LEGACY_POP=1 python3 -B runstackdiag.py 1800000 600000 v2:723 phase2:753 > "$out/stackdiag.focus.csv"
python3 -B runstackdiag.py 1800000 600000 > "$out/stackdiag.fix.csv"
python3 -B runpropagate.py 1800000 600000 > "$out/propagate.fix.csv"
for file in "$out"/*; do cmp "$file" "data/$(basename "$file")"; done
python3 -B rollroles.py data/roles.v2.csv
python3 -B rollproof.py data/roleproof.v2.csv
python3 -B rollarmproof.py data/proofarm.cbp.csv
python3 -B rollarmcheck.py data/armcheck.csv
python3 -B rollhazard.py data/hazard.v2.csv
python3 -B rollproofhazard.py data/proofhazard.v2.csv
python3 -B rollpropagate.py data/propagate.fix.csv
python3 -B rollorder.py data/order.v2.csv

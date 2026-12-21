#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
out=$1
build=$2
mkdir "$out"
# Include each original window code and each population.
function replay_anchor {
    "$build/obj_dir/VTop" "$1/$2.trace" "+ROM=$1/$2.hex" +loop_rule=1 "+window=$4" > "$out/${2}_$3.log"
    python3 -B route/read.py anchor "$out" "$5" "$2" "$3"
}
replay_anchor "$3" edn repeat 1 old45
replay_anchor "$4" cobs older 2 new9
replay_anchor "$5" rectpack repeat 1 eight
replay_anchor "$6" yxml exit 0 long
for g in old45 new9 eight long;do
    case "$g" in
        old45) data=$3;;
        new9) data=$4;;
        eight) data=$5;;
        long) data=$6;;
    esac
    python3 -B run.py "$build" "$data" "$out/$g" route/modes.json "$g" --jobs "${JOBS:-4}" > "$out/$g.log"
    tail -1 "$out/$g.log"
done

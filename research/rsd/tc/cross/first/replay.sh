#!/bin/bash
set -eu
ulimit -c 0
cd "$(dirname "$0")"
EXTRA_PATCH="$PWD/replay.py" bash ../../second/core/build.sh "$1"
mkdir "$3"
for k in exit literalE;do
    cycle=$(awk -F, -v mode="$k" '$2=="rectpack" && $3==mode {print $4}' ../probe/first.csv)
    opt=""
    if [ "$k" = literalE ];then opt=+tc_local;fi
    for mask in 0 3;do
        "$1/obj_dir/VTop" "$2/rectpack.trace" "+ROM=$2/rectpack.hex" +loop_rule=1 "+when=$cycle" "+change=$mask" $opt > "$3/rectpack_${k}_$mask.log"
    done
done

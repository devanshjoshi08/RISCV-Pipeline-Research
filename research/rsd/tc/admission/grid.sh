#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
w=$1
old=$2
extra=$3
extended=$4
eight=$5
fresh=$6
run() {
    local cohort=extra
    if [ "$2" = dev ]; then cohort=all; fi
    local name=train_$1_$2
    EXIT_TRAIN=$1 python3 -B ../run/execute.py "$w/admission2" "$w/$name" "$old" "$extra" "$3" --cohort "$cohort" --grid "$4" --jobs "${JOBS:-3}" |tee "$w/$name.log"
}
if [ "$#" -eq 7 ]; then
    run 0 transfer "$7" ct30,cl30,lp30,ct38,cl38,lp38
    for m in 30 38;do run "$m" transfer "$7" "ct$m,cl$m,lp$m";done
    exit 0
fi
run 0 patterns "$w/controlled2" ct30,ct38
for m in 30 38;do
    run "$m" patterns "$w/controlled2" "ct$m"
    run "$m" dev "$extended" "ct$m,cl$m,lp$m"
    run "$m" eight "$eight" "ct$m,cl$m,lp$m"
    run "$m" new "$fresh" "ct$m,cl$m,lp$m"
done

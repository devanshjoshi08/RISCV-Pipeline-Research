#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
w=$1
transfer=$2
run() {
    local k=$1;shift
    python3 -B ../../run/execute.py "$w/core" "$w/loopgsm_$k" "$w/null" "$w/null" "$transfer" --cohort extra --single gsm_dec --grid cl30,cl38,lp30,lp38 --jobs "${JOBS:-2}" "$@" |tee "$w/loopgsm_$k.log"
}
run suppress --force 0 --focus 14
run inject --force 536517 --focus 14
run placebo --force 0 --focus 15
run sweep --sweep 1

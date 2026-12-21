#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
same() {
    local target=$1
    shift
    "$@" >"$tmp/observed"
    cmp "$target" "$tmp/observed"
    echo "Verified admission/$target"
}
for series in stale development back transfer transfer_back;do
    same "$series.csv" python3 -B audit.py "$series"
done
same conflict.csv bash conflict.sh
python3 -B cost/check.py
same trace_effects.csv python3 -B score.py trace
same results.csv python3 -B score.py cycle
same budget.csv python3 -B budget.py
same independent.csv python3 -B independent.py
python3 -B cross.py
python3 -B ../transfer/rtl/verify_rtl.py
for g in gsm loopgsm rotate;do same "memory/$g.csv" python3 -B memory/check.py "$g";done
same memory/divergence.csv python3 -B memory/divergence.py
same memory/intervention.csv python3 -B memory/effects.py intervention
same memory/sensitivity.csv python3 -B memory/effects.py sensitivity
python3 -B memory/single/check.py
python3 -B memory/trigger/verify_trigger.py
same ../results.html python3 -B ../viewer.py

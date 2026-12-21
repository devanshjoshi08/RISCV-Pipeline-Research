#!/bin/bash
set -euo pipefail
run=$1
for p in cover duff gsm_dec; do
    for rule in 0 1 2; do
        "$run/obj_dir/VTop" "$2/$p.trace" "+ROM=$2/$p.hex" "+loop_rule=$rule" >"$run/test-${p}-$rule.log"
        echo "$p $rule"
        grep -E '^(OBS|SITE (5860|6164|7348|8244) )' "$run/test-${p}-$rule.log"
    done
done

#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
tests=(taken not_taken correct mispredict back_to_back stalled branch_followed_exception late_fault)
for test in "${tests[@]}"; do "$here/core_run.sh" "$test" baseline; done
for test in "${tests[@]}"; do "$here/core_run.sh" "$test" candidate; python3 "$here/core_compare.py" "$here/build/baseline/core_${test}.log" "$here/build/candidate/core_${test}.log"; done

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
    python3 -B execute.py "$w/core" "$w/$1" "$old" "$extra" "$2" --cohort "$3" --grid "$4" --jobs "${JOBS:-1}" |tee "$w/$1.log"
}
run extra_new "$fresh" extra cl38,ct41
run extra_eight "$eight" extra cl38
run extra_dev "$extended" all cl38

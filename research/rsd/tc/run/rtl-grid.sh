#!/bin/bash
# Guarded E27 pipeline with E24 dual-read SystemVerilog TAGE providing predictions.
set -euo pipefail
cd "$(dirname "$0")"
w=$1
old=$2
extra=$3
extended=$4
eight=$5
fresh=$6
run() {
    python3 -B execute.py "$w/rtl" "$w/$1" "$old" "$extra" "$2" --cohort "$3" --grid "$4" --jobs "${JOBS:-2}" |tee "$w/$1.log"
}
run rtlnew "$fresh" extra ct30,ct38
run rtleight "$eight" extra ct38
run rtldev "$extended" all ct38

#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
w=$1
old=$2
extra=$3
extended=$4
unseen=$5
run_grid() {
  python3 -B "$here/../e22/run.py" "$w/e27a" "$w/$1" "$old" "$extra" "$2" --sweep 1 --cohort "$3" --grid "$4" --jobs "${JOBS:-4}" | tee "$w/$1.log"
}
run_grid clearNew "$unseen" extra ct30,ct31,ct35,ct36,ct37,cl30,cl31
run_grid clearDev "$extended" all ct30,ct31,ct35,ct36,ct37,cl30,cl31

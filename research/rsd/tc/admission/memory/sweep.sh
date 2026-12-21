#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
w=$1
run() {
  python3 -B ../../run/execute.py "$w/core" "$w/rotate_$1" "$2" "$3" "$4" --cohort "$5" --grid "$6" --sweep 1 --jobs "${JOBS:-3}" |tee "$w/rotate_$1.log"
}
run transfer "$2" "$3" "$7" extra ct30,ct38,cl30,cl38
run new "$2" "$3" "$6" extra ct30,ct38,cl30,cl38
run dev "$2" "$3" "$4" all ct38,cl38
run eight "$2" "$3" "$5" extra ct38,cl38

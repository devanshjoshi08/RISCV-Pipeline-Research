#!/usr/bin/env bash
# E23 core and relocations from E13 and the extended BEEBS harness.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
w=$1
relocated=$2
extended=$3
core=$4
run_pair() {
  python3 -B "$here/../e22/run.py" "$core" "$w/$1" /unused /unused "$2" --cohort extra --grid ct30,ct31 --jobs "${JOBS:-4}" | tee "$w/$1.log"
}
for pad in 4 64 256; do
  for part in old ext; do
    run_pair "shift$part$pad" "$relocated/$part$pad"
  done
  run_pair "shiftpad$pad" "$extended/pad$pad"
done
run_pair repeated "$extended/long"

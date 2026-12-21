#!/usr/bin/env bash
# Input is the scratch directory prepared by prepare.sh.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
d=${1:?raw_serial, phase_split or phase12}
case "$d" in raw_serial|phase_split|phase12) ;; *) exit 2 ;; esac
tool=${OPENROAD:-openroad}
execute() {
  local step=$1 log=$2 stage=${3:-none} corner=${4:-cells}
  echo "set design $d; set stage $stage; set corner $corner; source $step.tcl" > "$d/$log.tcl"
  "$tool" -no_init -threads 1 -exit "$d/$log.tcl" > "$d/$log.log" 2>&1 ||
    { tail -12 "$d/$log.log"; return 1; }
}
shift
if (( $# == 0 )); then
  set -- mapped audit place fix corners globaltest
fi
for step in "$@"; do
  case $step in
    mapped|final) bash check.sh "$d" "$step" > "$d/$step.test" 2>&1 ;;
    globaltest) bash check.sh "$d" global > "$d/global.test" 2>&1 ;;
    audit|place|global|fix|route|extract|corners|rc|endpoints) execute "$step" "$step" ;;
    fixed|sta)
      stage=drt
      if [[ $step == fixed ]]; then stage=fixed; fi
      for lib in cells fast slow; do execute sta "$stage.$lib" "$stage" "$lib"; done ;;
    *) exit 2 ;;
  esac
  echo "$d $step complete"
done

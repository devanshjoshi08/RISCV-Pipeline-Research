#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
w=$1
old=$2
extra=$3
extended=$4
eight=$5
group=$6
# Additional alternatives in development are charged the same logical state.
grid=ct30,ct31,ct32,ct35,ct36,ct38,ct39,cl30,cl31,lp30,lp31,lp38
case $group in
    dev) imgs="$extended"; cohort=all; grid="$grid,ct40,ct41";;
    eight) imgs="$eight"; cohort=extra;grid="$grid,ct40,ct41";;
    new) imgs=$7; cohort=extra;;
    *) exit 2;;
esac
python3 -B execute.py "$w/core" "$w/$group" "$old" "$extra" "$imgs" --cohort "$cohort" --grid "$grid" --jobs "${JOBS:-3}" |tee "$w/$group.log"

#!/bin/bash
set -eu
cd "$(dirname "$0")"
EXTRA_PATCH="$PWD/patch.py" bash ../core/build.sh "$1"
mkdir "$3"
for i in {0..7}; do
    "$1/obj_dir/VTop" "$2/fastlz.trace" "+ROM=$2/fastlz.hex" +tc_local +loop_rule=2 "+scope=$i" >"$3/probe_$i.log"
done

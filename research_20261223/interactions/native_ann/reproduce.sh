#!/bin/sh
set -eu
cd "$(dirname "$0")"
# Assumes ../../memory/.build/ann already populated by memory/repeat_ann.sh.
sh extract.sh
sh compile.sh
sh time.sh > run.log 2>&1
python3 stats.py sift.csv fashion.csv > results.txt

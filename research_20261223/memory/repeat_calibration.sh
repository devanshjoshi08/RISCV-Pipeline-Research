#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset SP_ENGINE WA_CACHE ENERGY BOUND RANK CHECK
make .build/writecheck .build/lead .build/cohort .build/spatial .build/arrivals .build/capacity .build/arbitrary
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
sh spcheck.sh "$out"
export SP_ENGINE=1
python3 -B runarrive.py 1800000 600000 > "$out/arrival.sp1.csv"
python3 -B runspatial.py 1800000 600000 32 4 > "$out/spatial.32.4.sp1.csv"
python3 -B runwritecheck.py 1800000 600000 > "$out/writecheck.sp1.csv"
export WA_CACHE=2
ENERGY=1 python3 -B runlead.py 1800000 600000 0 > "$out/lead.wa2.csv"
BOUND=1 python3 -B runcohort.py 1800000 600000 0 > "$out/cohort.bound.wa2.csv"
python3 -B runspatial.py 1800000 600000 32 4 > "$out/spatial.wa2.csv"
python3 -B runcapacity.py 1800000 600000 > "$out/capacity.wa2.csv"
python3 -B runarbitrary.py 1800000 600000 > "$out/arbitrary.wa2.csv"
for file in "$out"/*.csv; do cmp "$file" "data/$(basename "$file")"; done
python3 -B rollsp.py 1 3
python3 -B rollwrite.py data/writecheck.sp1.csv
python3 -B rollarrive.py data/arrival.sp1.csv
python3 -B rollspatial.py data/spatial.32.4.sp1.csv data/spatial.wa2.csv
python3 -B rollenergy.py data/lead.wa2.csv
python3 -B rollbound.py data/cohort.bound.wa2.csv
python3 -B rollcapacity.py data/capacity.wa2.csv
python3 -B rollarbitrary.py data/arbitrary.wa2.csv

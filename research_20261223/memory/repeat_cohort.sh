#!/bin/sh
set -eu
cd "$(dirname "$0")"
make .build/cohort .build/lead .build/gate
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
unset BOUND RANK CHECK SP_ENGINE WA_CACHE ENERGY
CHECK=1 python3 -B runcohort.py 600000 200000 0 first_int first_infra v2:706. v2:710. v2:714. v2:721. v2:777. > "$out/cohort.smoke.csv"
python3 -B runcohort.py 1800000 600000 0 > "$out/cohort.0.csv"
RANK=1 python3 -B runcohort.py 1800000 600000 0 > "$out/cohort.rank.csv"
CHECK=1 BOUND=1 python3 -B runcohort.py 1800000 600000 0 > "$out/cohort.bound0.csv"
BOUND=1 python3 -B runcohort.py 1800000 600000 3 > "$out/cohort.bound3.csv"
python3 -B runlead.py 1800000 600000 0 > "$out/lead.0.csv"
python3 -B rungate.py 1800000 600000 0 > "$out/gate.0.csv"
for file in "$out"/*.csv; do cmp "$file" "data/$(basename "$file")"; done
python3 -B rollcohort.py data/cohort.0.csv
python3 -B rollcohortrank.py data/cohort.rank.csv
python3 -B rollbound.py data/cohort.bound*.csv
python3 -B rolllead.py data/lead.0.csv
python3 -B rollgate.py data/gate.0.csv

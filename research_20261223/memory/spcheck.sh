#!/bin/sh
set -eu
cd "$(dirname "$0")"
make .build/cohort .build/lead .build/gate
out=${1-data}
mkdir -p "$out"
unset BOUND RANK CHECK SP_ENGINE WA_CACHE ENERGY
set -- v2:706. v2:707. v2:708. v2:710. v2:714. v2:734. v2:777. phase2:707. phase2:708. phase2:714. phase2:734. phase2:777.
for engine in 1 3; do
  SP_ENGINE=$engine BOUND=1 python3 -B runcohort.py 1800000 600000 0 "$@" > "$out/cohort.bound.sp$engine.csv"
  SP_ENGINE=$engine python3 -B runlead.py 1800000 600000 0 "$@" > "$out/lead.sp$engine.csv"
  SP_ENGINE=$engine python3 -B rungate.py 1800000 600000 0 "$@" > "$out/gate.sp$engine.csv"
done

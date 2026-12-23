#!/bin/sh
set -eu
cd "$(dirname "$0")"
make .build/v2foot .build/v2pairs
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
for task in foot pairs; do
  set --
  if test "$task" = pairs; then set -- 9 3; fi
  python3 -B run.py --verify --exe "v2$task" 400000 2400000 "$@" > "$out/$task.first.csv"
  python3 -B run.py --verify --stage fresh --exe "v2$task" 400000 2400000 "$@" > "$out/$task.fresh.csv"
  python3 -B v2.py --verify "v2$task" 400000 2000000 "$@" > "$out/$task.v2.csv"
  python3 -B v2.py --verify --manifest spec26_phase2.csv "v2$task" 400000 1800000 "$@" > "$out/$task.phase2.csv"
  for f in "$out/$task".*.csv; do cmp "$f" "data/$(basename "$f")"; done
done
python3 -B rollfoot.py "$out"/foot.*.csv
python3 -B rollpair.py "$out"/pairs.*.csv

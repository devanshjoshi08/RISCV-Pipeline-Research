#!/bin/sh
set -eu
cd "$(dirname "$0")"
for i in 0 5 6 7 3 1 2 4; do
  args=$(sed -n "s|^.*race.py \(.*\) > v${i}.csv|\1|p" panel.sh)
  sh runner.sh race.py $args "stats-${i}.npz" > replay.tmp
  cmp "v${i}.csv" replay.tmp
done

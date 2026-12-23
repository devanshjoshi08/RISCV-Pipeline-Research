#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=${1:-.build/check}
mkdir -p "$out"
make .build/v2count .build/v2versions .build/v2cert .build/v2tempo
python3 -B run.py --exe v2versions --verify 400000 2400000 > "$out/versions.first.csv"
python3 -B v2.py --verify v2versions 400000 2000000 > "$out/versions.v2.csv"
python3 -B v2.py --manifest spec26_phase2.csv --verify v2count > "$out/count.phase2.csv"
python3 -B run.py --exe v2cert --stage first,adj,fresh --verify 400000 2400000 > "$out/cert.cbp.csv"
head -25 "$out/cert.cbp.csv" > "$out/cert.first.csv"
python3 -B v2.py v2cert 400000 2000000 > "$out/cert.v2.csv"
python3 -B v2.py --manifest spec26_phase2.csv v2cert 400000 1800000 > "$out/cert.phase2.csv"
for mode in '2 1 1' '3 0 1' '1 1 1' '2 1 0'; do
    set -- $mode
    stage=first,fresh
    if [ "$mode" = '2 1 1' ]; then stage=first,adj,fresh; fi
    python3 -B run.py --exe v2tempo --stage "$stage" 400000 2400000 "$1" "$2" "$3" > "$out/tempo.$1.$2.$3.csv"
done
for f in versions.first.csv versions.v2.csv count.phase2.csv cert.cbp.csv cert.first.csv cert.v2.csv cert.phase2.csv tempo.2.1.1.csv tempo.3.0.1.csv tempo.1.1.1.csv tempo.2.1.0.csv; do cmp "$out/$f" "data/$f"; done
python3 -B rollcert.py data/cert.cbp.csv data/cert.v2.csv data/cert.phase2.csv
python3 -B rolltime.py data/tempo.*.csv

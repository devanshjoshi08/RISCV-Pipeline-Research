#!/bin/sh
# Re-run bounded pilot and holdout sweeps serially. Optional first argument output.
set -eu
cd "$(dirname "$0")"
out=${1:-.build/check}
mkdir -p "$out"
unset QDROP
make .build/v2events .build/v2buckets .build/v2ranks .build/v2tails .build/rankcheck
.build/rankcheck 250000 > "$out/rankcheck.revive.csv"
cmp "$out/rankcheck.revive.csv" data/rankcheck.revive.csv
python3 -B run.py --exe v2buckets --verify 400000 2400000 1 19 > "$out/buckets.first.csv"
python3 -B v2.py --verify v2buckets 400000 2000000 1 19 > "$out/buckets.v2.csv"
for h in first v2; do cmp "$out/buckets.$h.csv" "data/buckets.$h.csv"; done
for mode in '1 0 0' '9 0 0' '13 0 0' '9 0 4' '9 24 0'; do
    set -- $mode
    for h in first v2 fresh phase2; do
        file=ranks.$h.$1.$2.$3.csv
        case "$h" in
            first) python3 -B run.py --exe v2ranks 400000 2400000 "$@" > "$out/$file" ;;
            v2) python3 -B v2.py v2ranks 400000 2000000 "$@" > "$out/$file" ;;
            fresh)
                [ "$1 $2" = '9 0' ] || continue
                python3 -B run.py --verify --stage fresh --exe v2ranks 400000 2400000 "$@" > "$out/$file" ;;
            phase2)
                [ "$1 $2" = '9 0' ] || continue
                python3 -B v2.py --verify --manifest spec26_phase2.csv v2ranks 400000 1800000 "$@" > "$out/$file" ;;
        esac
        cmp "$out/$file" "data/$file"
    done
done
for tail in 0 24; do
    python3 -B run.py --stage first,fresh --exe v2tails 400000 2400000 9 "$tail" > "$out/tails.cbp.9.$tail.csv"
    python3 -B v2.py v2tails 400000 2000000 9 "$tail" > "$out/tails.v2.9.$tail.csv"
    python3 -B v2.py --manifest spec26_phase2.csv v2tails 400000 1800000 9 "$tail" > "$out/tails.phase2.9.$tail.csv"
    for h in cbp v2 phase2; do cmp "$out/tails.$h.9.$tail.csv" "data/tails.$h.9.$tail.csv"; done
done
python3 -B rollranks.py data/ranks.*.csv
python3 -B compare_age.py data/tails.*.csv

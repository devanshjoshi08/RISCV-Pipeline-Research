#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 -B aeron/layout.py
sh aeron/build.sh layout
out=$(mktemp -d scratch/aeron/layout.XXXXXX)
echo "$out"
for seed in 7719 66984 99045;do
    scratch/aeron/layout "$seed" 9 >"$out/layout$seed.csv"
done
python3 -B aeron/layout_score.py "$out"/layout*.csv >"$out/report.txt"
python3 -B aeron/layout_score.py --stable "$out"/layout*.csv >"$out/matched.txt"
sed -n '22,31p;52,61p;82,91p;112,121p' "$out/report.txt"

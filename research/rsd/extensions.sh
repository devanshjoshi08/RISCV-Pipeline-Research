#!/usr/bin/env bash
# Reproduce E12 to E17 from the two paths printed at the start of replay.sh.
set -euo pipefail
cd "$(dirname "$0")"
prior=$1
base=$2
suite="$prior/bench"
upython=${UNICORN_PYTHON:-python3}
export JOBS=${JOBS:-4}
work=$(mktemp -d "${TMPDIR:-/tmp}/rsd-extensions.XXXXXXXX")
echo "New extension builds, logs and simulations will remain in $work"
test -f "$base/md/memory.csv" && test -f "$prior/layout/cases256/summary.csv"
cmp "$base/md/memory.csv" preliminary/memory.csv
cmp "$suite/reference.csv" workloads/reference.csv
mkdir "$work/extra-input"
cp "$suite/suite.tgz" "$work/extra-input/"
"$upython" -B holdout/prepare.py "$base/src/Processor" "$work/extra-input"
bash e12/reproduce.sh "$suite" "$work/extra-input"
bash e13/build.sh "$work/mdp"
for group in extra old sort; do
    python3 -B e13/run.py "$work/mdp" "$base" "$suite" "$work/extra-input" "$work/$group" --group "$group" --jobs "$JOBS"
    cmp "e13/$group/summary.csv" "$work/$group/summary.csv"
done
python3 -B audit/verify_e13.py "$work" | tee "$work/verified-e13.txt"
cmp "$work/verified-e13.txt" audit/verified-e13.txt
bash e14/build.sh "$work/hybrid"
python3 -B e14/run.py "$work/hybrid" "$suite" "$work/extra-input" "$work/e14"
cmp e14/summary.csv "$work/e14/summary.csv"
bash e15/build.sh "$work/single"
python3 -B e15/run.py "$work/single" "$base" "$work/e15"
for f in e15/*.txt; do
    if [[ $f != e15/analysis.txt ]]; then cmp "$f" "$work/e15/${f##*/}"; fi
done
python3 -B e15/analyze.py "$work/e15" | cmp - e15/analysis.txt
python3 -B audit/verify_e15.py --raw "$work/e15" | cmp - audit/verified-e15-raw.txt
bash e16/run.sh "$work/hybrid" "$suite" "$work/extra-input" "$prior/layout" "$work/layouts"
for pad in 4 64 256; do
    cmp "$work/layouts/run$pad/summary.csv" "e16/$pad/summary.csv"
    for g in ext old; do
        cmp "$work/layouts/$g$pad/branches.csv" "e16/$pad/$g-branches.csv"
        cmp "$work/layouts/$g$pad/reference.csv" "e16/$pad/$g-reference.csv"
    done
done
bash e17/build.sh "$work/banks"
bash e17/run.sh "$work/banks" "$suite" "$work/extra-input" "$work/layouts" "$work/e17"
for pad in 0 4 64 256; do
    cmp "$work/e17/$pad/summary.csv" "e17/$pad/summary.csv"
done
python3 -B audit/verify_banks.py "$work" --e16 "$work/layouts" --source-check "$work/hybrid" "$work/banks" | cmp - audit/verified-banks.txt
bash check.sh
echo 'E12 to E17 reproduced.'

#!/bin/bash
# Inputs in discovery/README.md. Run in clean scratch after e19 and discovery/inputs.
set -euo pipefail
cd "$(dirname "$0")/.."
w=$1
old=$2
extra=$3
layouts=$4
extended=$5
unseen=$6
run_group() {
    local stage=$1 group=$2 images=$3 cohort=$4 models=$5
    shift 5
    python3 -B e22/run.py "$w/e${stage}a" "$w/$group" "$old" "$extra" "$images" --cohort "$cohort" --grid "$models" --jobs "${JOBS:-4}" "$@" |tee "$w/$group.log"
    cmp "$w/$group/summary.csv" "e$stage/$group.csv"
}
bash e22/build.sh "$w/e22a"
run_group 22 anchors "$extended" development anchors
run_group 22 primary "$extended" all primary
run_group 22 controls "$extended" development controls
run_group 22 alternate "$extended" all alternate
run_group 22 sweep "$extended" all transfer --sweep 1
for value in 0 64681; do
    run_group 22 "matmult$value" "$extended" all transfer --single matmult-int --force "$value" --focus 454
done
bash discovery/screen.sh "$w"
bash e23/build.sh "$w/e23a"
run_group 23 stage23 "$extended" all ct30,ct31,ct32,ct33
run_group 23 ageclear "$extended" all ct30,ct31 --sweep 1
run_group 23 inputA "$extended" pair-a ct30,ct31
run_group 23 inputB "$extended" pair-b ct30,ct31
run_group 23 secondary "$extended" all wg30,wg31,cl30,cl31,ct8,ct9
run_group 23 unseen23 "$unseen" extra ct30,ct31,ct32,ct33
run_group 23 unseenSweep "$unseen" extra ct30,ct31 --sweep 1
run_group 23 unseenAlt "$unseen" extra wg30,wg31,cl30,cl31,ct0,ct8,ct9
bash e24/build.sh "$w/e24a"
run_group 24 rtlunseen "$unseen" extra ct30,ct31
run_group 24 rtlorig "$extended" all ct30,ct31
run_group 24 rtlinputB "$extended" pair-b ct30,ct31
python3 -B e24/audit.py "$w" "$w/attribution" "$old" "$extra" "$extended" "$unseen" |cmp - e24/audit24.log
for stem in programs sites;do cmp "$w/attribution/$stem.csv" "e24/$stem.csv";done
bash e25/build.sh "$w/e25a"
bash e25/run.sh "$w" "$old" "$extra" "$extended" "$unseen"
bash e26/layout.sh "$w" "$layouts" "$extended" "$w/e23a"
bash e27/build.sh "$w/e27a"
bash e27/run.sh "$w" "$old" "$extra" "$extended" "$unseen"
bash e28/run.sh "$w"
for cohort in rv spec late;do cmp "$w/$cohort-cap.csv" "e28/$cohort-cap.csv";done
bash e29/clear.sh "$w" "$old" "$extra" "$extended" "$unseen"
bash e29/build.sh "$w/e29a"
bash e29/rtl.sh "$w" "$old" "$extra" "$extended" "$unseen"
bash e30/run.sh "$w" "$old" "$extra" "$extended" "$unseen"
python3 -B discovery/compare.py "$w"

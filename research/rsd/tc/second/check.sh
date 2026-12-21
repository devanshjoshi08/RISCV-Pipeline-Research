#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
t=$(mktemp -d "${TMPDIR:-/tmp}/tc-transfer.XXXXXXXX")
trap 'rm -rf "$t"' EXIT
match() {
    local expected=$1
    shift
    python3 -B "$@" >"$t/result"
    cmp "$t/result" "$expected"
}
python3 -B memory/verify_memory.py
python3 -B memory/score.py >"$t/memory"
python3 -B inputs/verify.py
match inputs/movements.csv inputs/verify_sim.py
match fold/columns.json fold/design.py
for v in core fold;do
    for k in results summary;do match "$v/$k.csv" core/score.py "$v" "$k";done
done
for k in proof agreement churn;do match "incidence/$k.csv" "incidence/$k.py";done
match incidence/incidence.csv incidence/check.py
match incidence/losses.csv incidence/check.py --sites
match parallel/summary.csv parallel/report.py
python3 -B checkpoint/verify.py
python3 -B minimal/verify.py
python3 -B minimal/preset.py
python3 -B minimal/horizon.py
python3 -B loopcheck/check.py
python3 -B loopcheck/guard_check.py
for k in results summary counts;do
    match "loop/$k.csv" loop/score.py "$k"
    match "loop/guard_$k.csv" loop/score.py "$k" --guard
done
for k in audit changes;do match "loop/$k.csv" loop/score.py "$k";done
python3 -B newapps/qa.py
for k in results summary counts;do match "validation/$k.csv" validation/verify.py "$k";done
for k in report influence sites;do match "independent/$k.csv" independent/check.py "$k";done
match independent/attribution.csv independent/attribution.py
match cobs/results.csv cobs/verify.py
match cobs/alias.csv cobs/alias.py
python3 -B perturb/qa.py
python3 -B perturb/site_review.py
for k in results summary sites;do
    match "perturb/data_$k.csv" rotate/score_variants.py data "$k"
    match "rotate/new9_$k.csv" rotate/score_variants.py new9 "$k"
done
for k in results summary;do match "rotate/old45_$k.csv" rotate/score_variants.py old45 "$k";done
echo 'Second-core checks passed.'

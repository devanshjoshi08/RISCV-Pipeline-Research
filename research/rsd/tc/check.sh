#!/usr/bin/env bash
# Offline checks require the Python standard library and a C++17 toolchain.
set -euo pipefail
cd "$(dirname "$0")"
src=$PWD
t=$(mktemp -d "${TMPDIR:-/tmp}/tc-offline.XXXXXXXX")
trap 'rm -rf "$t"' EXIT
python3 -B manifest.py
same() {
    local expected=$1
    shift
    python3 -B "$@" >"$t/actual"
    cmp "$expected" "$t/actual"
    echo "Verified $expected"
}
same screen/report.txt screen/report.py
same regions/summary.csv regions/score.py
same rotation/summary.csv rotation/score.py
same parity/results.csv parity/score.py
same parity/paired.csv parity/paired.py
same run/summary.csv run/score.py
same in_core/results.csv in_core/score.py
same referee/classes.txt referee/classes.py
same referee/native.txt referee/native.py
same referee/calibration.csv referee/calibration.py
same referee/witnesses.txt referee/calibration.py --witnesses
same review/projections.txt review/projections.py
same review/cbp.txt review/cbp.py
same review/final.txt review/cbp.py logs12.json.xz causal.json.xz
python3 -B review/regions.py > "$t/a"
sed '/^PASS 57 XZ/d' review/regions.txt > "$t/b"
cmp "$t/a" "$t/b"
for suffix in '' '12' '_causal';do
    python3 -B "cbp/score$suffix.py" >"$t/results" 2>"$t/report"
    cmp "$t/results" "cbp/results$suffix.csv"
    cmp "$t/report" "cbp/report$suffix.txt"
done
echo 'Checked 120 CBP runs, 95 regions, and all paired contrasts.'
(
    cd "$t"
    python3 -B "$src/physical/summarize.py" "$src/physical/reports"
    python3 -B "$src/physical/sweep.py" "$src/physical/reports"
    python3 -B "$src/physical/endpoints.py" "$src/physical/reports"
    for f in paths physical checks sensitivity coverage rc_sweep endpoints;do cmp "$src/physical/$f.csv" "$f.csv";done
)
python3 -B audit/test_verify.py
python3 -B audit/verify.py
python3 -B audit/attribution.py
python3 -B in_core/verify_core.py
same referee/histories.csv referee/histories.py
same referee/development.csv referee/histories.py --dev
same run/attribution.csv run/attribute.py
same shadow/scores.csv shadow/check.py
same shadow/report.txt shadow/score.py
same referee/shadow.txt referee/shadow.py
bash admission/offline.sh
bash second/check.sh
bash cross/check.sh
bash survival/check.sh
echo 'Offline verification complete. See README for new simulations and synthesis.'

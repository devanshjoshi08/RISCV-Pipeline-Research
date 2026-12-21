#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d "${TMPDIR:-/tmp}/rsd-tables.XXXXXXXX")
trap 'rm -f "$work/out" && rmdir "$work"' EXIT
python3 -B - <<'PY'
from pathlib import Path
from hashlib import sha256
rows = Path('SHA256SUMS').read_text().splitlines()
for row in rows:
    digest, name = row.split('  ',1)
    if sha256(Path(name).read_bytes()).hexdigest() != digest:
        raise SystemExit('Changed record '+name)
print(len(rows), 'archived records match')
PY
python3 -B audit/verify_e7.py >"$work/out"
cmp "$work/out" audit/verified-e7.txt
for name in analyze jump_analysis lane_analysis; do
    python3 -B "experiments/$name.py" >"$work/out"
    target=$name
    if [[ $name == analyze ]]; then target=analysis; fi
    cmp "$work/out" "audit/$target.txt"
done
echo 'E1 to E11 archived analyses match.'
python3 -B e12/analyze.py | cmp - e12/analysis.txt
python3 -B e12/holdout.py | cmp - e12/held-results.txt
python3 -B e13/analyze.py e13 "$work" > "$work/out"
cmp "$work/out" e13/analysis.txt
for table in ranking gaps pairwise effects; do
    cmp "$work/$table.csv" "e13/$table.csv"
    rm "$work/$table.csv"
done
python3 -B e14/analyze.py | cmp - e14/analysis.txt
python3 -B e15/analyze.py | cmp - e15/analysis.txt
python3 -B audit/verify_e15.py | cmp - audit/verified-e15.txt
echo 'E12 to E15 archived analyses match.'
python3 -B e16/analyze.py | cmp - e16/analysis.txt
echo 'E16 layout comparisons match.'
python3 -B e17/analyze.py | cmp - e17/analysis.txt
echo 'E17 component comparisons match.'
python3 -B audit/check_archive.py | cmp - audit/verified-output.txt
echo "Raw output archive matches."
python3 -B - <<'PY'
from pathlib import Path
from hashlib import sha256
rows=Path('discovery/SHA256SUMS').read_text().splitlines()
for line in rows:
    digest,name=line.split('  ',1)
    if sha256(Path(name).read_bytes()).hexdigest()!=digest:
        raise SystemExit('Changed research record '+name)
print(len(rows),'additional research records match')
PY
bash discovery/check.sh

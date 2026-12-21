#!/bin/bash
# Portable offline verification. Rebuilding the model tests is separate.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d "${TMPDIR:-/tmp}/dcheck.XXXXXXXX")
trap 'rm -rf "$out"' EXIT
export PYTHONDONTWRITEBYTECODE=1
python3 -B audit/e19_verify.py > "$out/e19"
sed '$d' audit/e19_raw.txt |cmp - "$out/e19"
python3 -B audit/e19_collision.py |cmp - audit/e19_collision.txt
python3 -B e21/score.py |cmp - e21/score.csv
python3 -B e23/score.py e23/rv23.csv e23/cbp23.csv |cmp - e23/score23.csv
echo 'E18–E23 history, predictor and screening audits match.'
python3 -B champ/score.py |cmp - champ/score.txt
python3 -B cbp-time/report.py |cmp - cbp-time/summary.txt
python3 -B cbp-later/archive_check.py
python3 -B cbp-later/report.py |cmp - cbp-later/summary.txt
python3 -B e28/score.py |cmp - e28/summary.csv
python3 -B audit/e28_verify.py > "$out/e28"
sed '/^spec checked region choices/,$d' audit/e28_raw.txt |cmp - "$out/e28"
echo 'External trace and capacity checks match.'
for stage in 25 27;do
    python3 -B "audit/e$stage.py" --csv "$out/check.csv" > "$out/report"
    cmp "$out/report" "audit/e$stage.txt"
    cmp "$out/check.csv" "audit/e$stage.csv"
done
python3 -B discovery/records.py
python3 -B e29/audit.py |cmp - e29/audit.txt
python3 -B discovery/results.py |cmp - discovery/results.txt
echo 'Hardware equivalence, independent loop audits and all cycle comparisons match.'
python3 -B attribution/attribute.py --out "$out/paired"
for file in active detail groups programs sites states;do
    cmp "attribution/$file.csv" "$out/paired/$file.csv"
done
python3 -B - "$out/paired" <<'PY'
import gzip,sys
from pathlib import Path
name='disagreements.csv.gz'
if gzip.decompress((Path(sys.argv[1])/name).read_bytes())!=gzip.decompress((Path('attribution')/name).read_bytes()):
    raise ValueError('disagreement trace')
print('All recorded branch disagreements and per-site aggregates match.')
PY
python3 -B discovery/programs.py |cmp - discovery/programs.csv
python3 -B audit/e30.py "$out/e30.csv" > "$out/e30.txt"
cmp audit/e30.csv "$out/e30.csv"
cmp audit/e30.txt "$out/e30.txt"
echo 'Independent corrected-core measurements and comparisons match.'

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
echo 'All archived analyses match.'

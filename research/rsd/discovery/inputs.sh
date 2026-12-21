#!/bin/bash
# Add the extra traces to the scratch directory from e19/reproduce.sh.
set -euo pipefail
cd "$(dirname "$0")/.."
w=$1
extended=$2
unseen=$3
py=${UNICORN_PYTHON:-python3}
"$py" -B e18/trace.py "$w/exttrace" "$extended" "$extended/branches.csv" |cmp - e22/exttrace.log
"$py" -B e18/trace.py "$w/trace-unseen" "$unseen" "$unseen/branches.csv" |cmp - e24/trace-unseen.log
"$py" -B e18/trace.py "$w/trace-pair-b" "$extended/pair-b" "$extended/pair-b/branches.csv" |cmp - e24/trace-pair-b.log
git clone -q https://github.com/ramisheikh/cbp2025.git "$w/cbp"
git -C "$w/cbp" checkout -q --detach 607496629452740887dc1b90a46834cc90dda1e0
bash external/fetch.sh "$w/cbpdata"
python3 -B external/reader.py "$w/cbp" "$w/cbpdata" "$w/cbp-traces" |cmp - external/reader.csv
curl -fsSL https://zenodo.org/api/records/10960004 -o "$w/spec.json"
python3 -B champ/fetch.py "$w/spec" "$w/spec.json"
cmp "$w/spec/sources.csv" champ/sources.csv
"$py" -B champ/convert.py "$w/spec" "$w/specbranches"
cmp "$w/specbranches/manifest.csv" champ/manifest.csv
python3 -B e28/regions.py "$w"
cmp "$w/late/sources.csv" e28/sources.csv
cmp "$w/latebranches/manifest.csv" e28/manifest.csv

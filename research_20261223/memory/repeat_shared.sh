#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=${1:-.build/check_shared}
mkdir -p "$out"
for name in shared pin retry grouped; do sh "$name.sh" "$out"; done
for f in data/shared.*.csv data/pin.*.csv data/retry.*.csv data/group.*.csv; do cmp "$f" "$out/${f##*/}"; done
python3 -B rollshared.py data/shared.*.csv data/pin.*.csv data/group.*.csv
python3 -B rollretry.py data/retry.*.csv

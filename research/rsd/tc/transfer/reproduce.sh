#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
python=${UNICORN_PYTHON:-python3}
processor=$1
work=$2
cache=${3:-"$(dirname "$work")/archives"}
"$python" -B "$here/build.py" "$processor" "$work" --cache "$cache"
"$python" -B "$here/diagnose.py" "$work" >"$work/mergesort.csv"
for name in reference branches audit attempts manifest mergesort; do
    cmp "$here/$name.csv" "$work/$name.csv"
done
echo "Matched all six tables."

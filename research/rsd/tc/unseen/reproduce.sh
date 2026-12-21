#!/bin/sh
# Run from any directory. Set UNICORN_PYTHON to a Python with Unicorn and Pillow.
set -eu
processor=${1:?Pass the baseline RSD Processor directory}
out=${2:?Pass an empty or nonexistent output directory}
here=$(CDPATH='' cd "$(dirname "$0")" && pwd)
py=${UNICORN_PYTHON:-python3}
export PYTHONDONTWRITEBYTECODE=1
"$py" "$here/prepare.py" "$processor" "$out" --cache "${3:-$(dirname "$out")/archives}"
"$py" "$here/audit.py" "$out"
"$py" "$here/outputs.py" "$out"
"$py" "$here/oversize.py" "$out"
for file in attempts reference branches manifest audit outputs excluded; do
    cmp "$here/$file.csv" "$out/$file.csv"
done
printf '%s\n' 'Matched all seven tables, including image, register, branch and result checks.'

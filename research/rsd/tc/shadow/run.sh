#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
w=$1
old=$2
extra=$3
fresh=$4
sed "s|art=.*|art=$(cd ../run && pwd)|;s@^mkdir -p ../Project/@python3 -B $PWD/patch.py\nmkdir -p ../Project/@" ../run/build.sh > "$w/build-shadow.sh"
bash "$w/build-shadow.sh" "$w/mirror"
python3 -B ../run/execute.py "$w/mirror" "$w/shadow" "$old" "$extra" "$fresh" --cohort extra --grid ct30,ct38 --jobs "${JOBS:-1}" |tee "$w/shadow.log"

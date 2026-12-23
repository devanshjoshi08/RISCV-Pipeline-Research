#!/bin/sh
set -eu
cd "$(dirname "$0")/../../frontier/music"
export PYTHONDONTWRITEBYTECODE=1 UV_OFFLINE=1
loc=../../audit/integer
shasum -a 256 -c "$loc/inputs.sha256"
date -u
sh metal.sh "$loc/replay.py" >"$loc/check.txt"
date -u
sh metal.sh "$loc/trial.py" >"$loc/trial.csv" 2>"$loc/trial.log"
date -u

#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
python3 -B "$here/../../../run/execute.py" "$1" "$2" /tmp/x /tmp/x "$3" \
    --cohort extra --single gsm_dec --grid ct38,cl30,ct30,cl38 --jobs 2

#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
python3 -B manifest.py
python3 -B fetch/check.py
python3 -B audit/verify.py
python3 -B reuse/verify.py

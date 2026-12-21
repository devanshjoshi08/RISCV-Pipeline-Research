#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -B score.py
python3 -B audit/check.py
python3 -B crosscheck.py

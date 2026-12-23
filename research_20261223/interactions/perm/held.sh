#!/bin/sh
set -eu
cd "$(dirname "$0")"
sh runner.sh held.py 1024 0 same > compare0.csv
sh runner.sh held.py 1024 12 same > compare12.csv
python3 held_summary.py compare0.csv compare12.csv > matched.txt

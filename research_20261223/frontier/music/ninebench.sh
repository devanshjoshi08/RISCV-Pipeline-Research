#!/bin/sh
set -eu
date -u
sh metal.sh nine_loop.py 8 12 124527 0 > nine.csv
date -u
sh metal.sh nine_loop.py 8 12 127788 50 > nine50.csv
date -u
python3 -B score9.py nine nine50

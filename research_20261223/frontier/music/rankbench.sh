#!/bin/sh
set -eu
date -u
sh metal.sh integer_loop.py 12 18 441277 0 > ranked.csv
date -u
sh metal.sh integer_loop.py 12 18 103219 50 > ranked50.csv
date -u
python3 intscore.py ranked ranked50

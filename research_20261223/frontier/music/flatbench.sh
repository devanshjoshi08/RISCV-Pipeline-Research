#!/bin/sh
set -eu
date -u
sh metal.sh flat_loop.py 8 0 8 441277 > flat_8_0.csv
date -u
sh metal.sh flat_loop.py 8 50 8 103219 > flat_8_50.csv
date -u
sh metal.sh flat_loop.py 9 0 8 124527 > flat_9_0.csv
date -u
sh metal.sh flat_loop.py 9 50 8 127788 > flat_9_50.csv
date -u
python3 -B flat_score.py > flat_means.csv

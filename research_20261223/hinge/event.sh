#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 -B hinge/event.py
sh hinge/build.sh event
for seed in 21506 8572 71629;do
 scratch/hinge/event 6 "$seed" >"hinge/event$seed.csv"
done
python3 -B hinge/event_table.py hinge/event[0-9]*.csv >hinge/event.txt
python3 -B hinge/event_table.py --stable hinge/event[0-9]*.csv >hinge/event-stable.txt
grep -E '^(480 240|0 216|phase 480 240 read|phase 0 216 own|delay)' hinge/event.txt

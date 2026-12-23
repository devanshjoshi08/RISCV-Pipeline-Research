#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 -B hinge/stable.py hinge/graph*.*.csv hinge/pulse*.csv hinge/quiet*.csv >hinge/stable-counts.txt
python3 -B hinge/graph.py scratch/hinge/stable/graph*.*.csv >hinge/graph-stable.txt
python3 -B hinge/pulse_table.py scratch/hinge/stable/pulse*.csv >hinge/pulse-stable.txt
python3 -B hinge/quiet.py scratch/hinge/stable/quiet*.csv >hinge/quiet-stable.txt

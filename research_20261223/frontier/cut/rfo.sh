#!/bin/sh
set -eu
make probe
export SP_ENGINE=1
export WA_CACHE=2
CHECK=1 ONE=706.stockfish_r.sp2 N=200000 SERVICE=1 python3 run.py spec26 > service_rfo_check.csv
CHECK=1 ONE=706.stockfish_r.sp2 N=200000 python3 run.py spec26 > branch_rfo_check.csv
WA_CACHE=1 python3 run.py spec26 > normal_alloc.csv
python3 run.py cbp0_0 spec26 > normal_rfo.csv
COUPLE=1 python3 run.py cbp0_0 spec26 > couple_rfo.csv
SERVICE=1 python3 run.py cbp0_0 spec26 > service_rfo.csv
cd ../loops
make laps
python3 run.py cbp0_0 spec26 > laps_rfo.csv

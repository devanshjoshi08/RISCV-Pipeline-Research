#!/bin/sh
set -eu
make route
for m in 1 2 3; do SP_ENGINE=$m python3 run.py spec26 > "route_sp$m.csv"; done
cd ../guards
make gate tiers
SP_ENGINE=1 EXE=./gate python3 run.py spec26 >gate_sp1.csv
SP_ENGINE=1 python3 run.py spec26 >tiers_sp1.csv
cd ../cut
make probe
SP_ENGINE=1 COUPLE=1 python3 run.py spec26 > couple_sp1.csv
SP_ENGINE=1 SERVICE=1 python3 run.py spec26 > service_sp1.csv
SP_ENGINE=1 python3 run.py spec26 > normal_sp1.csv

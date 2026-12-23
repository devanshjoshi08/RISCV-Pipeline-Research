set -eu
date -u
(cd ../trio && python3 -B runcadence.py >runcadence.log)
date -u
python3 -B run.py >run.log
python3 -B score.py >table.csv
date -u

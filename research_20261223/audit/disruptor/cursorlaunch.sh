set -eu
date -u
python3 -B cursorrun.py >cursor.log
python3 -B cursorscore.py >cursor.csv
date -u

set -eu
date -u
python3 -B rotation.py
python3 -B rotrun.py >rotrun.log
python3 -B rotscore.py >rot.csv
date -u

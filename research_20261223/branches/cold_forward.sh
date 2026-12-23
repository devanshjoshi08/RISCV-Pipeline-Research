set -eu
python3 cold_run.py --scale 1024 --label F server gtrace_v2 spec26
python3 cold_run.py --scale 1024 --label Q --bits 12 --perceptron 64 --reuse server gtrace_v2 spec26

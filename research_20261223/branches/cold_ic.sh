set -eu
python3 cold_run.py --label IC32 --scale 1024 --icache 32 server gtrace_v2 spec26
python3 cold_run.py --label IC256 --scale 1024 --icache 256 --reuse server gtrace_v2 spec26
python3 cold_run.py --label IC32Q --scale 1024 --icache 32 --bits 12 --perceptron 64 --reuse server gtrace_v2 spec26

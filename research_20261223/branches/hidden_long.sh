set -eu
mask=$(((1<<7)+(1<<22)+(1<<31)+(1<<42)+(1<<45)+(1<<55)+(1<<60)))
# 4M warmup macros include all prior exposed server windows.
python3 hidden_run.py --label Tail --mask "$mask" --pack 2 --warmup 4000000 server_long

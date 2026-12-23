set -eu
pick='^(benchbase-tpcc|dacapo-spring|renaissance-finagle-chirper|nodeapp|bravo|merced|sierra.a.3|tango|723.llvm|web_0)'
mask=$(((1<<15)-1))
python3 hidden_run.py --label L0 --mask "$mask" --profile 1 --pack 2 --match "$pick" server gtrace_v2 spec26 cbp0_0
python3 hidden_run.py --label L1 --mask "$mask" --profile 2 --pack 2 --match "$pick" --reuse server gtrace_v2 spec26 cbp0_0

set -eu
pick='^(benchbase-tpcc|dacapo-spring|renaissance-finagle-chirper|nodeapp|bravo|merced|sierra.a.3|tango|723.llvm|web_0)'
mask=$((2+128+(1<<30)+(1<<31)))
python3 hidden_run.py --label N --mask "$mask" --pack 1 --match "$pick" server gtrace_v2 spec26 cbp0_0

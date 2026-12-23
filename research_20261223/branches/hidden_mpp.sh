set -eu
pick='^(benchbase-tpcc|dacapo-spring|renaissance-finagle-chirper|nodeapp|bravo|merced|sierra.a.3|tango|723.llvm|web_0)'
mask=$(((1<<22)+(1<<45)+((1<<54)-(1<<46))+(1<<54)))
python3 hidden_run.py --label J --mask "$mask" --pack 2 --match "$pick" server gtrace_v2 spec26 cbp0_0

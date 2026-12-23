set -eu
pick='^(benchbase-tpcc|dacapo-spring|renaissance-finagle-chirper|nodeapp|bravo|merced|sierra.a.3|tango|723.llvm|web_0)'
mask=$((2+128+(1<<13)+(1<<30)-(1<<22)))
python3 hidden_run.py --label F --mask "$mask" --pack 1 --match "$pick" server gtrace_v2 spec26 cbp0_0

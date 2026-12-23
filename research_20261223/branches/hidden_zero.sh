set -eu
pick='^(benchbase-tpcc|dacapo-spring|renaissance-finagle-chirper|nodeapp|bravo|merced|sierra.a.3|tango|723.llvm|web_0)'
mask=$(((1<<30)+(1<<31)+(1<<41)+(1<<42)+(1<<45)))
python3 hidden_run.py --reuse --label D --delay 0 --seed 0 --mask "$mask" --pack 2 --match "$pick" server gtrace_v2 spec26 cbp0_0

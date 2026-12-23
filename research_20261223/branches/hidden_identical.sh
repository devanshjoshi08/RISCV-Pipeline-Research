set -eu
pick='^(benchbase-tpcc|dacapo-spring|renaissance-finagle-chirper|nodeapp|bravo|merced|sierra.a.3|tango|723.llvm|web_0)'
mask=$(python3 -c 'print(sum(1<<i for i in [0,1,5,11,15,18]+list(range(24,34))))')
python3 hidden_run.py --label G --mask "$mask" --profile 3 --pack 2 --seed 1 --fixed-drain --match "$pick" server gtrace_v2 spec26 cbp0_0

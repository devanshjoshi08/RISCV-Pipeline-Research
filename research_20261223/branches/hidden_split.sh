set -eu
pick='^(benchbase-tpcc|dacapo-spring|renaissance-finagle-chirper|nodeapp|bravo|merced|sierra.a.3|tango|723.llvm|web_0)'
# Repeat the three base streams for reproducibility. Modes 7..12 split
# tagged global histories from SC and control the source of training.
python3 hidden_run.py --label S --mask 8075 --pack 1 --match "$pick" server gtrace_v2 spec26 cbp0_0

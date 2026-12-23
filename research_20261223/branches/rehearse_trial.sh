set -eu
pick='^(benchbase-tpcc|dacapo-spring|nodeapp|bravo|sierra.a.3|tango|723.llvm|706.stockfish|web_0|int_0|compress_0|media_0|605.mcf|625.x264|641.leela)'
python3 rehearse.py --match "$pick" --label P server gtrace_v2 spec26 spec cbp0_0
python3 rehearse.py --reuse --match "$pick" --lag 384 --label L server gtrace_v2 spec26 spec cbp0_0

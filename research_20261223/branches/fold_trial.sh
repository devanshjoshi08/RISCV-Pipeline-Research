set -eu
pick='^(dacapo-spring|tango|723.llvm|706.stockfish|web_0|int_0|641.leela)'
python3 fold_screen.py --match "$pick" --label P server gtrace_v2 spec26 spec cbp0_0

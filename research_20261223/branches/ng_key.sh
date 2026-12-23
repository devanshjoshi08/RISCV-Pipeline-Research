set -eu
pattern='^(media_0|web_0|723.llvm|706.stockfish|753.ns3|benchbase-tpcc|nodeapp|dacapo-spring|renaissance-finagle-chirper|whiskey)'
python3 ng_run.py --label K --match "$pattern" --mask 7681 --stop 1 cbp0_0 spec26 server

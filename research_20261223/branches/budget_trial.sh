set -eu
pattern='^(media_0|web_0|723.llvm|706.stockfish|753.ns3|benchbase-tpcc|nodeapp|dacapo-spring|renaissance-finagle-chirper|whiskey)'
python3 budget_run.py --label P --match "$pattern" cbp0_0 spec26 server
python3 budget_run.py --label P --match "$pattern" --remove 1 --mask 3 cbp0_0 spec26 server
python3 budget_run.py --label P --match "$pattern" --remove 2 --mask 5 cbp0_0 spec26 server

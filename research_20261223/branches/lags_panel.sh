set -eu
rest='^(?!(media_0|web_0|723.llvm|706.stockfish|753.ns3|benchbase-tpcc|nodeapp|dacapo-spring|renaissance-finagle-chirper|whiskey)).*'
# base, c32, c32y, c8, every
python3 lags_run.py --label X --mask 8231 --exe temp/lags/lags --match "$rest" spec26 server cbp0_0
python3 lags_run.py --label X --mask 8231 --exe temp/lags/lags cbp1_0 gtrace_v2 spec

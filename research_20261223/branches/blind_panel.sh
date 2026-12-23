set -eu
rest='^(?!(media_0|web_0|723.llvm|706.stockfish|753.ns3|benchbase-tpcc|nodeapp|dacapo-spring|renaissance-finagle-chirper|whiskey)).*'
# base, oppPC, uncapped GH, shift, shiftOpp
python3 blind_run.py --label X --mask 5393 --exe temp/blind/blind --match "$rest" spec26 server cbp0_0
python3 blind_run.py --label X --mask 5393 --exe temp/blind/blind cbp1_0 gtrace_v2 spec

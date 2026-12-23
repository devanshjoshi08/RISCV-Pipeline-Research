set -eu
# K and P cover the discovery pilot. L adds a control with lags aligned to
# 5-bit branch boundaries (d=1..32), lengths up to 112 control transfers.
pilot='^(media_0|web_0|723.llvm|706.stockfish|753.ns3|benchbase-tpcc|nodeapp|dacapo-spring|renaissance-finagle-chirper|whiskey)'
rest="^(?!${pilot#^}).*"
# stock exact deep key3 pc3 key2 stream
mask=$((1+2+32+512+1024+4096+8192))
python3 ng_run.py --label X --mask "$mask" gtrace_v2
python3 ng_run.py --label X --mask "$mask" --match "$rest" --reuse server spec26 cbp0_0
python3 ng_run.py --label X --mask "$mask" --reuse cbp1_0 spec
python3 ng_run.py --label L --mask 8193 --match "$pilot" --reuse cbp0_0 spec26 server

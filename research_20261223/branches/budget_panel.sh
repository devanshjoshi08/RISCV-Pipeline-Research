set -eu
# The ten-case pilot is preserved separately. The remaining 62 cases are a
# transfer screen because earlier unbounded and six-bank probes saw them.
rest='^(?!(media_0|web_0|723.llvm|706.stockfish|753.ns3|benchbase-tpcc|nodeapp|dacapo-spring|renaissance-finagle-chirper|whiskey)).*'
set -- --label X --match "$rest" spec26 server cbp0_0
python3 budget_run.py --mask 1173 "$@"
python3 budget_run.py --mask 1173 --label X --exe temp/budget/budget cbp1_0 gtrace_v2 spec
python3 budget_run.py --remove 2 --mask 5 "$@"
python3 budget_run.py --remove 2 --mask 5 --label X --exe temp/budget/budget cbp1_0 gtrace_v2 spec

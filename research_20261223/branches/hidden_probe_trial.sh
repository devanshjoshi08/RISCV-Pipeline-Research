set -eu
pick='^(benchbase-tpcc|dacapo-spring|nodeapp|bravo|sierra.a.3|tango)'
python3 hidden_probe.py --match "$pick" --label T server gtrace_v2

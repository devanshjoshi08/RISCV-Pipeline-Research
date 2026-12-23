set -eu
# Previously exposed B14 cases, disjoint from T for this probe study.
pick='^(?!(benchbase-tpcc|dacapo-spring|nodeapp|bravo|sierra.a.3|tango))'
python3 hidden_probe.py --match "$pick" --label R server gtrace_v2 --select tv_only bim_restore assert_low p1 strong solo plus32 flip force1 force3 mark

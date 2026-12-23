set -eu
pick='^(benchbase-tpcc|dacapo-spring|nodeapp|bravo|sierra.a.3|tango)'
# Repeat original controls with probe formula assertions, then challenge them
# under persistent per-PC global T or on-allocation BTB-resident T priors.
python3 hidden_probe.py --match "$pick" --label Check server gtrace_v2 --select tv_only bim_restore assert_low p1 strong solo flip force1 force3 mark
for bias in 0 3;do
  python3 hidden_probe.py --reuse --match "$pick" --label "Prior$bias" --bim "$bias" server gtrace_v2 --select tv_only nr_skip assert_low p1
  python3 hidden_probe.py --reuse --match "$pick" --label "Slot$bias" --slot "$bias" server gtrace_v2 --select tv_only nr_skip assert_low p1 strong solo
done

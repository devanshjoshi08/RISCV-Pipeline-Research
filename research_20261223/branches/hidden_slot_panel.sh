set -eu
pick='^(?!(benchbase-tpcc|dacapo-spring|nodeapp|bravo|sierra.a.3|tango))'
pilot='^(benchbase-tpcc|dacapo-spring|nodeapp|bravo|sierra.a.3|tango)'
python3 hidden_probe.py --match "$pick" --label SlotR --slot 0 server gtrace_v2 --select tv_only assert_low p1
python3 hidden_probe.py --reuse --match "$pick" --label PriorR --bim 0 server gtrace_v2 --select tv_only assert_low p1 solo
python3 hidden_probe.py --reuse --match "$pilot" --label PriorSolo --bim 0 server gtrace_v2 --select solo

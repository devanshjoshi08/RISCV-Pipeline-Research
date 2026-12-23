set -eu
# Secondary challenge on previously inspected GTrace data. No blind claim.
# Matched keyed replacement seed. Compare conventional restore (28 probes)
# to a single skewed-pair probe without reading or training BIM on misses.
python3 hidden_probe.py --label Later --seed 1 gtrace_last --select tv_only assert_low solo
python3 hidden_probe.py --label LaterT --seed 1 --bim 0 --reuse gtrace_last --select tv_only assert_low solo

set -eu
# Diagnostic selection after inspecting earlier outcomes; additional sierra names
# intentionally not pooled as independent evidence. No claims of generality.
pattern='^(bravo|merced|sierra.a.3|tango|nodeapp-nodeapp|dacapo-spring|benchbase-wikipedia|whiskey|723.llvm|web_0)'
# Explicit modulo-32 reference arithmetic. Verify against nominal digests.
mask=$(( 1+2+512+4096+((1<<25)-(1<<14)) ))
python3 ng_run.py --label Gap --variant mod32 --mask "$mask" --match "$pattern" gtrace_v2 server spec26 cbp0_0

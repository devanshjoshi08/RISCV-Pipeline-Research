set -eu
pattern='^(bravo|merced|sierra.a.3|tango|nodeapp-nodeapp|dacapo-spring|benchbase-wikipedia|whiskey|723.llvm|web_0)'
mask=$((1+((1<<36)-(1<<25))))
python3 ng_run.py --label Nest --variant mod32 --mask "$mask" --match "$pattern" gtrace_v2 server spec26 cbp0_0

set -eu
pick='^(sierra.a.3|dacapo-spring|723.llvm|web_0)'
# Controls for behavior in the exact arithmetic of Gpredict and Gupdate.
for variant in mask64 zero32 wide; do
 python3 ng_run.py --variant "$variant" --label "A$variant" --match "$pick" --mask 4099 gtrace_v2 server spec26 cbp0_0
done
python3 ng_run.py --variant mod32 --reuse --label Araw --match "$pick" --mask 4099 --scale 0 gtrace_v2 server spec26
python3 ng_run.py --variant wide --reuse --label Awide --match "$pick" --mask 4099 --delay 64 gtrace_v2 server spec26 cbp0_0
python3 ng_run.py --variant wide2 --label Awide2 --match "$pick" --mask 4097 --delay 64 gtrace_v2 server spec26 cbp0_0

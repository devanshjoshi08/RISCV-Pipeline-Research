set -eu
# Renewed strong controls. 4k native, 16k keyed. ASSERT_LOW physically
# short-circuits all SC score reads on recovered conditional target misses.
mask=$(python3 -c "print(sum(1<<i for i in [22,31,42,45,55,56,60,63]))")
python3 hidden_run.py --label B --mask "$mask" --pack 2 server gtrace_v2
mask2=$(((1<<22)+(1<<31)+(1<<42)+(1<<45)+(1<<47)+(1<<55)))
python3 hidden_run.py --reuse --label K --size 16384 --seed 1 --mask "$mask2" --pack 2 server gtrace_v2

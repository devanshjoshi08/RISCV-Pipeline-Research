set -eu
shasum -a 256 -c hidden_frozen.sha256
python3 hidden_late.py
mask=$(python3 -c 'print(sum(1<<i for i in [7,22,31,41,42,55,56,60,63]))')
strong=$(python3 -c 'print(sum(1<<i for i in [7,22,31,63]))')
extra=$(python3 -c 'print(1<<63)')
for size in 4096 16384; do
  python3 hidden_run.py --label "Last$size" --size "$size" --mask "$mask" --pack 2 gtrace_last
  python3 hidden_run.py --reuse --label "LastNT$size" --size "$size" --mask "$strong" --pack 2 --bim -4 gtrace_last
  python3 hidden_run.py --reuse --label "LastHB$size" --size "$size" --mask "$extra" --pack 2 --hidden-base gtrace_last
  python3 hidden_run.py --reuse --label "LastHBNT$size" --size "$size" --mask "$extra" --pack 2 --bim -4 --hidden-base gtrace_last
done

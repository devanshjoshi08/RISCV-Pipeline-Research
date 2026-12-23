#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d .build/split-run.XXXXXXXX)
echo "New files in $out"
for name in layout sweep half chain queue walk
do
 c++ -std=c++20 -O3 -Wall -Wextra -Wpedantic "cohere/$name.cpp" -o "$out/$name"
done
c++ -std=c++20 -O3 -Wall -Wextra -Wpedantic cohere/incidence.cpp -lz -o "$out/incidence"
for name in layout sweep half chain queue walk;do otool -tvV "$out/$name" > "$out/$name.asm";done
REPEAT=9 "$out/layout" > "$out/layout.pilot.csv"
SUB=1 MAXLOAD=4 REPEAT=13 SEED=119 "$out/layout" > "$out/layout.read.csv"
SUB=1 MAXLOAD=1 NEAR=1 REPEAT=11 SEED=194 "$out/layout" > "$out/layout.near.csv"
WHICH=0 "$out/sweep" > "$out/layout.mark.csv"
WHICH=1 "$out/sweep" > "$out/layout.order.csv"
WHICH=2 REPEAT=5 "$out/sweep" > "$out/layout.dist2.csv"
"$out/half" > "$out/half.core.csv"
WHICH=1 "$out/half" > "$out/half.mark.csv"
REPEAT=5 "$out/chain" 32 512 4096 > "$out/chain.small.csv"
REPEAT=5 "$out/chain" 8192 16384 32768 > "$out/chain.big.csv"
"$out/queue" > "$out/half.queue.csv"
"$out/walk" 1024 32768 262144 1048576 > "$out/graphwalk.csv"
"$out/incidence" ../scratch/traces/cbp/*_0.gz > "$out/half.cbp0.csv"
cmp data/half.cbp0.csv "$out/half.cbp0.csv"
python3 -B cohere/shape.py "$out/layout.mark.csv" "$out/layout.order.csv"
python3 -B cohere/halves.py "$out/half.core.csv" "$out/half.mark.csv"
python3 -B cohere/chain_score.py "$out/chain.small.csv" "$out/chain.big.csv"
python3 -B cohere/queue_score.py "$out/half.queue.csv"
python3 -B cohere/walk_score.py "$out/graphwalk.csv"
python3 -B cohere/incidence.py "$out/half.cbp0.csv"

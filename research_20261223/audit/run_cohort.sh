#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
src=../frontier/select
sed '/^int main(int argc,char\*\*argv){/,$d' out_tree.cc > tree_helpers.inc
c++ -std=c++20 -O3 -ffp-contract=off -Wno-deprecated-declarations -Wno-return-type cohort.cc -framework Accelerate -o cohort
for model in smol qwen; do
    if [ "$model" = smol ];then set -- "$src/cache/model.safetensors" 30536 "$src/contexts.txt" "$src/cache/hidden.f32"
    else set -- ../scratch/traces/frontier_select/qwen.safetensors 32288 "$src/qcontexts.txt" "$src/cache/q.hidden.f32"; fi
    for layout in binary beam latebinary latebeam; do
        ./cohort "$src/cache/$model.$layout.tree" "$@" >"cohort_$model.$layout.csv"
    done
done

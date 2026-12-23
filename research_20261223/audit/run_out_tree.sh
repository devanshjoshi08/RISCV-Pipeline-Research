#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
src=../frontier/select/cache
c++ -std=c++20 -O3 -ffp-contract=off -Wno-deprecated-declarations -Wno-return-type out_tree.cc -framework Accelerate -o out_tree
for model in smol qwen; do
    if [ "$model" = smol ];then set -- "$src/model.safetensors" 30536
    else set -- ../scratch/traces/frontier_select/qwen.safetensors 32288; fi
    for layout in binary beam; do
        ./out_tree "$src/$model.$layout.tree" "$@" >"tree_$model.$layout.csv"
    done
done

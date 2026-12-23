#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
src=../frontier/select
sed '/^int main(int argc,char\*\*argv){/,$d' out_tree.cc > tree_helpers.inc
c++ -std=c++20 -O3 -ffp-contract=off -Wno-deprecated-declarations -Wno-return-type binary_screen.cc -framework Accelerate -o binary_screen
for model in smol qwen; do
    if [ "$model" = smol ];then set -- "$src/cache/model.safetensors" 30536
    else set -- ../scratch/traces/frontier_select/qwen.safetensors 32288; fi
    for tag in early late;do
        name="reject_${model}_${tag}_2"
        ./binary_screen "$name.tree" "$@" "$name" > "binary_${model}_${tag}.csv"
    done
done

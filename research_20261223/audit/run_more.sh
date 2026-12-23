#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
src=../frontier/select
python3 -B reject_more.py
sed '/^int main(int argc,char\*\*argv){/,$d' out_tree.cc | sed 's/nodes==31||nodes==63/nodes==31||nodes==63||nodes==85/' > tree_helpers.inc
c++ -std=c++20 -O3 -ffp-contract=off -Wno-deprecated-declarations -Wno-return-type reject_more.cc -framework Accelerate -o reject_more
for width in 2 4;do
    for model in smol qwen;do
        if [ "$model" = smol ];then set -- "$src/cache/model.safetensors" 30536; ctx="$src/contexts.txt"
        else set -- ../scratch/traces/frontier_select/qwen.safetensors 32288; ctx="$src/qcontexts.txt"; fi
        for exitname in early late;do
            name="reject_${model}_${exitname}_${width}"
            ./reject_more "$name.tree" "$@" "$name.draft" "$ctx" "$name" > "${name}_more.csv"
        done
    done
done

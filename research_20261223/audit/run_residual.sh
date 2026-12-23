#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
src=../frontier/select/cache
sed '/^int main(int argc,char\*\*argv){/,$d' out_tree.cc > tree_helpers.inc
c++ -std=c++20 -O3 -ffp-contract=off -Wno-deprecated-declarations -Wno-return-type residual.cc -framework Accelerate -o residual
./residual "$src/smol.latebinary.tree" "$src/model.safetensors" 30536 draft_state_smol.f32 > residual_smol.csv
./residual "$src/qwen.latebinary.tree" ../scratch/traces/frontier_select/qwen.safetensors 32288 draft_state_qwen.f32 > residual_qwen.csv

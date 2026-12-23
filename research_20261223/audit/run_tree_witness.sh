#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
src=../frontier/select/cache
python3 -B tree_witness.py
c++ -std=c++20 -O3 -ffp-contract=off -Wno-deprecated-declarations -Wno-return-type tree_witness.cc -framework Accelerate -o tree_witness
./tree_witness "$src/smol.binary.tree" "$src/model.safetensors" 30536 > smol_tree_witness.csv
./tree_witness "$src/qwen.binary.tree" ../scratch/traces/frontier_select/qwen.safetensors 32288 > qwen_tree_witness.csv

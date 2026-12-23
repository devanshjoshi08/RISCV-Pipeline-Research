#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1
c++ -std=c++20 -O3 -ffp-contract=off -Wno-deprecated-declarations -Wno-return-type reject_shape.cc -framework Accelerate -o reject_shape
./reject_shape reject_smol_late_2.tree ../frontier/select/cache/model.safetensors 30536 > reject_shape_smol.csv
./reject_shape reject_qwen_late_2.tree ../scratch/traces/frontier_select/qwen.safetensors 32288 > reject_shape_qwen.csv

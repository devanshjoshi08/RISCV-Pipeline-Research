#!/bin/sh
# Run from audit/ with the shared, pinned cache already staged.
set -eu
export VECLIB_MAXIMUM_THREADS=1
src=../frontier/select
python3 -B out_controls.py
for stem in out_gate out_numeric out_controls; do
    c++ -O3 -std=c++20 -ffp-contract=off -Wno-deprecated-declarations -Wno-return-type "$stem.cc" -framework Accelerate -o "$stem"
done
for model in smol qwen; do
    if [ "$model" = smol ]; then
        dst=out_gate
        set -- 576 49152 "$src/contexts.txt" "$src/cache/hidden.f32" "$src/cache/model.safetensors" 30536
    else
        dst=out_qwen
        set -- 896 151936 "$src/qcontexts.txt" "$src/cache/q.hidden.f32" ../scratch/traces/frontier_select/qwen.safetensors 32288
    fi
    ./out_gate "$@" 0 >"$dst.csv" 2>"$dst.log"
    ./out_numeric "$@" >"out_numeric_$model.csv"
    ./out_controls "$@" 0 >"out_controls_$model.csv" 2>"out_controls_$model.log"
done
python3 -B out_score.py

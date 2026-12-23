#!/bin/sh
set -eu
cd "$(dirname "$0")"/../..
export MLX_ENABLE_TF32=0 UV_OFFLINE=1
out=audit/mdlm
if [ "$1" = raw ]; then export ORIGINAL=1; else export PATCHED=1;out="$out/patched"; fi
for target in $2;do
    case "$target" in
        check) sh order/python.sh audit/mdlm/invariant.py >"$out/distribution.txt" ;;
        witness) sh order/python.sh audit/mdlm/witness.py >"$out/replay.txt" ;;
        time) sh order/python.sh audit/mdlm/panel.py >"$out/panel.csv" 2>"$out/panel.log"
              sh order/python.sh audit/mdlm/challenge.py >"$out/paired.csv" 2>"$out/paired.log"
              python3 -B audit/mdlm/stats.py >"$out/stats.txt" ;;
    esac
done

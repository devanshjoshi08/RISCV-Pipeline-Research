#!/bin/sh
set -eu
cd "$(dirname "$0")"
export MLX_ENABLE_TF32=0
sh ../../order/python.sh fused.py "$@"

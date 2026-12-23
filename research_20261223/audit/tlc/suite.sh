#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
export UV_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 MLX_ENABLE_TF32=0
date -u
sh order/python.sh audit/tlc/check.py >audit/tlc/check.txt
date -u
sh order/python.sh audit/tlc/paired.py >audit/tlc/paired.csv 2>audit/tlc/paired.log
date -u

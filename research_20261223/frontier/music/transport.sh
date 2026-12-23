#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
uv run --no-project --python 3.12 --with numpy==2.4.2 python3 axes.py
c++ -std=c++20 -O3 -ffp-contract=off transport.cc -framework Accelerate -o work/transport
work/transport "$@"

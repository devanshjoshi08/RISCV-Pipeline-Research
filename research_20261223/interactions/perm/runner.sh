#!/bin/sh
set -eu
cd "$(dirname "$0")"
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false
uv run --offline --no-project --python 3.12 --with torch==2.15.0 --with numpy --with tokenizers==0.22.2 python "$@"

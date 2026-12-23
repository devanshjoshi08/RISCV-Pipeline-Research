#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false
exec uv run --no-project --python 3.12 --with mlx==0.32.1 --with numpy==2.4.2 --with tokenizers==0.22.2 python3 -B "$@"

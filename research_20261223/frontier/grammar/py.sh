#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1 OMP_NUM_THREADS=1
exec uv run --no-project --python 3.12 --with llguidance==1.11.0 --with numpy==2.4.2 python3 -B "$@"

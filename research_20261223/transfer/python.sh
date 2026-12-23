#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false
exec uv run --no-project --python 3.12 --with torch==2.11.0 --with transformers==4.57.6 --with 'numpy==2.4.2' python3 -B "$@"

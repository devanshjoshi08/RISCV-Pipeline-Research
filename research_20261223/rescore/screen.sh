#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
uv run --offline --no-project --python 3.12 --with numpy==2.4.2 python3 -B rescore/screen.py music-a music-t voice-a voice-t

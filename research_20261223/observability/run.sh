#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p scratch/observability
python3 -B -c 'import sys;sys.path.insert(0,"branches");import ng_source;ng_source.fresh()'
c++ -std=c++20 -O3 -fwrapv -Ibranches/temp/ng observability/probe.cc -o scratch/observability/probe
scratch/observability/probe >scratch/observability/raw.csv 2>scratch/observability/lengths.txt
scratch/observability/probe pairs >scratch/observability/pairs.csv 2>scratch/observability/lengths2.txt
mv scratch/observability/raw.csv scratch/observability/pairs.csv observability/

#!/bin/sh
set -eu
python3 reject_headers.py
sed '/^int main(/,$d' reject.mm > cache/reject_nom.hh
c++ -std=c++20 -O3 -fobjc-arc -ffp-contract=off -Icache -I. residual.mm -framework Accelerate -framework Foundation -framework Metal -framework MetalPerformanceShaders -o cache/residual
VECLIB_MAXIMUM_THREADS=1 cache/residual

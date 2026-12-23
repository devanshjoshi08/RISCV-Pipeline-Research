#!/bin/sh
set -eu
c++ -std=c++20 -O3 -dynamiclib ranktest.cc -o work/ranktest.dylib
sh metal.sh ranktest.py

#!/bin/sh
set -eu
python3 -B stage.py
inc=work/zstd-1.6.0/lib/decompress
cc -std=c11 -O2 -DNDEBUG -I"$inc" -c independent.c -o work/independent.o
c++ -std=c++20 -O3 -Iwork/zstd-1.6.0/lib "$1.cc" work/independent.o /opt/homebrew/lib/libzstd.a -o "work/$1"

#!/bin/sh
set -eu
python3 -B stage.py
inc=work/zstd-1.6.0/lib/decompress
for name in observe block;do
 cc -std=c11 -O2 -DNDEBUG -I"$inc" -c "work/$name.c" -o "work/$name.o"
done
c++ -std=c++20 -O3 -Iwork/zstd-1.6.0/lib "$1.cc" work/observe.o work/block.o /opt/homebrew/lib/libzstd.a -o "work/$1"

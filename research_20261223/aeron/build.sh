#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if [ ! -f scratch/aeron/c/aeron_publication.c ];then
  python3 -B aeron/fetch.py >scratch/aeron.retrieved
fi
shasum -a 256 -c aeron/vendor.sha256 > scratch/aeron/checked.log
src=scratch/aeron/c
dir=scratch/aeron
for item in "$src/aeron_publication.c" "$src/aeron_image.c" aeron/bridge.c;do
    clang -O3 -std=gnu11 -I"$src" -mcpu=native -fno-strict-aliasing -ffunction-sections -c "$item" -o "$dir/$(basename "$item" .c).o"
done
clang++ -std=c++20 -O3 -mcpu=native -Wall -Wextra -Werror "aeron/$1.cc" "$dir"/aeron_publication.o "$dir"/aeron_image.o "$dir"/bridge.o -Wl,-dead_strip -o "$dir/$1"

#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 -B aeron/claim.py
sh aeron/build.sh smoke
dir=scratch/aeron
clang -O3 -std=gnu11 -I"$dir/c" -mcpu=native -fno-strict-aliasing -ffunction-sections -c aeron/claim_bridge.c -o "$dir/claim_bridge.o"
clang++ -std=c++20 -O3 -mcpu=native -Wall -Wextra -Werror aeron/claim.cc "$dir"/aeron_publication.o "$dir"/aeron_image.o "$dir"/claim_bridge.o -Wl,-dead_strip -o "$dir/claim"

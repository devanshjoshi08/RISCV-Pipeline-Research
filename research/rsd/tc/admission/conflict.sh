#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
art=$PWD
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
echo 'body_pc,history,policy,index,first_tag,second_tag,body_misses,exit_misses'
for type in 0 1; do
    f=patch.py
    control=EXIT_TRAIN
    if [ "$type" = 1 ];then f=fallback.py; control=EXIT_FALLBACK;fi
    (
        cd "$tmp"
        for file in tage reduced hyst;do cp "$art/../../compact/tage.hpp" "$file.hpp";done
        printf '#include "tage.hpp"\nextern "C" void e22_report(){\n}\n' >direction.cpp
        python3 -B "$art/$f"
        sed '/extern "C"/,$d' direction.cpp >policy.hpp
        "${CXX:-c++}" -std=c++17 -O2 -Wall -Wextra -Werror -fsanitize=undefined -fno-sanitize-recover=all -DFALLBACK=$type -I. -I"$art/../theory" "$art/conflict.cpp" -o test
        for m in 30 38;do
            if [ "$type" = 0 ]; then env "$control=0" ./test "$m";fi
            env "$control=$m" ./test "$m"
        done
    )
done

#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p .build
out=$(mktemp -d .build/callback.XXXXXX)
printf 'New isolated callback timing files in %s\n' "$out"
cxx=${CXX:-c++}
"$cxx" --version
"$cxx" -O3 -std=c++20 wait/outparam.cc wait/outmain.cc -o "$out/outparam"
"$cxx" -O2 -fno-stack-protector -std=c++20 wait/outparam.cc wait/outmain.cc -o "$out/outalt"
for tag in outparam outalt; do
    otool -tvV "$out/$tag" | awk '/^_/{take=/^__Z(7operate|6choose)/} take' > "$out/$tag.asm"
done
for seed in 550533 61091 740812; do "$out/outparam" "$seed" > "$out/m5_outparam_$seed.csv"; done
for seed in 1731 9210 99446; do "$out/outalt" "$seed" > "$out/m5_outalt_$seed.csv"; done
python3 -B wait/outscore.py "$out"/m5_outparam_*.csv "$out"/m5_outalt_*.csv

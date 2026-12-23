#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d .build/raw.XXXXXX)
verify(){
  cfg=$1; out="$tmp/raw.$2.csv"
  python3 -B raw/run.py 1200000 200000 "$cfg" > "$out"
  cmp "data/raw.$2.csv" "$out"
}
export PREFIXES=first,v2 RAW_ROLE=0 SCREEN=screen WORD_SHIFT=3
verify 9 screen9
verify 13 screen13
PREFIXES=v2 RAW_ROLE=1 verify 9 screen9r1
PREFIXES=v2 RAW_ROLE=2 verify 9 screen9r2
export PREFIXES=first,v2 RAW_ROLE=1 SCREEN=filter
verify 9 filter9r1
verify 13 filter13r1
WORD_SHIFT=2 verify 9 filter4B
PREFIXES=fresh,phase2 WORD_SHIFT=3 verify 9 filter9r1h

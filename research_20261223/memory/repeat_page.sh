#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p .build
out=$(mktemp -d .build/page.XXXXXX)
trap 'rm -rf "$out"' EXIT
test_group(){
   export PREFIXES=$1
   export SCREEN=$2
   python3 -B page/run.py 1200000 200000 9 > "$out/$3"
   cmp "$out/$3" "data/$3"
}
test_group first,v2 alias page.alias9.csv
test_group fresh,phase2 alias page.aliastest9.csv
test_group first,v2 residency page.res9.csv
test_group first,v2 shadow page.shadow9.csv
test_group fresh,phase2 shadow page.shadowtest9.csv
python3 -B page/falsify.py

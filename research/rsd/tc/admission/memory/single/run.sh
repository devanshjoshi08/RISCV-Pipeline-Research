#!/bin/bash
# New output root, patched simulator root, old, extra, extended, recent and transfer images.
set -euo pipefail
cd "$(dirname "$0")"
test "$#" -eq 7
python3 -B freeze.py | cmp - selection.csv
out=$1
mkdir "$out"
while IFS=, read -r cohort program table focus source first_cycle at raw p12 misses; do
    case "$cohort" in
        cohort) continue ;;
        dev|eight) group=all; images=$5 ;;
        new) group=extra; images=$6 ;;
        transfer) group=extra; images=$7 ;;
        *) exit 1 ;;
    esac
    for arm in suppress inject; do
        force=0
        if test "$arm" = inject; then force=$at; fi
        name="${program}_${table}_${arm}"
        echo "Starting $name $focus $force"
        python3 -B ../../../run/execute.py "$2" "$out/$name" "$3" "$4" "$images" \
            --cohort "$group" --single "$program" --grid "${table}30,${table}38" \
            --jobs 2 --focus "$focus" --force "$force"
    done
done <selection.csv

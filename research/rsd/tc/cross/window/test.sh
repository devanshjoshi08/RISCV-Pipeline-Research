#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
out=$1
suite=$2
mkdir "$out"
for group in long old45 new9 eight;do
    case "$group" in
        long) batch=$6;file=long;;
        old45) batch=$3;file=modes;;
        new9) batch=$4;file=modes;;
        eight) batch=$5;file=modes;;
    esac
    python3 -B run.py "$suite/matched" "$batch" "$out/$group" "window/$file.json" "$group" --jobs "${JOBS:-4}" >"$out/$group.log"
    tail -1 "$out/$group.log"
    if [ "$group" = long ];then
        for arm in native ordinary;do
            python3 -B run.py "$suite/$arm" "$batch" "$out/$arm" "window/$arm.json" long --jobs "${JOBS:-4}" >"$out/$arm.log"
            tail -1 "$out/$arm.log"
        done
    fi
done

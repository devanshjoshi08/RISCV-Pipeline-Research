#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir "$1"
for mode in matched ordinary native;do
    patch=longer
    raw=0
    case "$mode" in matched) patch=matched;;native) raw=1;;esac
    RAW_ONLY=$raw EXTRA_PATCH="$PWD/$patch.py" bash ../../second/core/build.sh "$1/$mode"
done

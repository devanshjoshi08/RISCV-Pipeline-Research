#!/bin/bash
# After a fresh simulation, in a disposable checkout only.
set -euo pipefail
cd "$(dirname "$0")"
for label in "${@:2}";do
    case "$label" in
        stale|development|back|transfer|transfer_back) ;;
        *) exit 2;;
    esac
    tmp=$(mktemp)
    python3 -B audit.py "$label" "$1" >"$tmp"
    if [ -e "$label.csv" ];then cmp "$label.csv" "$tmp";else cp "$tmp" "$label.csv";fi
    echo "$label verified $(( $(wc -l <"$tmp") - 1 ))"
    rm "$tmp"
done

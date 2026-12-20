#!/bin/bash
set -euo pipefail
d=$1
mkdir -p "$d"
for group in int fp media compress infra web; do
    if [[ ! -e "$d/$group.xz" ]]; then
        if curl --fail --silent --show-error --location --max-time 120 --retry 2 --range 0-25165823 --max-filesize 25165824 "https://zenodo.org/records/15883615/files/$group.tar.xz" -o "$d/$group.part" && [[ $(wc -c < "$d/$group.part") -eq 25165824 ]]; then
            mv "$d/$group.part" "$d/$group.xz"
            echo "Acquired $group"
        else
            echo "Unavailable $group"
        fi
    fi
done

#!/bin/sh
set -eu
cd "$(dirname "$0")"
dst=$(pwd)
cd ../../frontier/music
UV_OFFLINE=1 sh metal.sh "$dst/$1"

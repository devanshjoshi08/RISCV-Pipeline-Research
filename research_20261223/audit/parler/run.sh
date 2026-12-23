#!/bin/sh
set -eu
cd "$(dirname "$0")"
UV_OFFLINE=1 sh ../../transfer/python.sh check.py "$@"

#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c pre.sha256
shasum -a 256 -c cache.txt
./search.tmp 128 17 < sift.tmp > sift.csv
./search.tmp 784 17 < fashion.tmp > fashion.csv

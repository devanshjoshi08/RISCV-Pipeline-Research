#!/bin/sh
set -eu
cd "$(dirname "$0")"
sh cpu.sh mdlm.py > reference.txt
sh cpu.sh compare.py >> reference.txt
cat reference.txt

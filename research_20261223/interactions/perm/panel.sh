#!/bin/sh
set -eu
cd "$(dirname "$0")"
[ "${1:-}" = resume ] || sh runner.sh race.py 64 conf unconditional 45121 > v0.csv
sh runner.sh race.py 64 sqrt science 45122 > v1.csv
sh runner.sh race.py 64 floor code 45123 > v2.csv
sh runner.sh race.py 64 soft unconditional 45124 > v3.csv
sh runner.sh race.py 64 conf science 45125 > v4.csv
sh runner.sh race.py 128 conf code 45126 > v5.csv
sh runner.sh race.py 128 sqrt unconditional 45127 > v6.csv
sh runner.sh race.py 128 floor science 45128 > v7.csv

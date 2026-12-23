#!/bin/sh
set -eu
cd "$(dirname "$0")"
w=../.work/congruence
mkdir -p "$w"
export PYTHONPATH=../../memory/.build/xpkgs
python3.12 -B challenge.py > "$w/corners.csv"
python3.12 -B positive.py > "$w/positive.csv"
unset PYTHONPATH
python3 -B onehot.py > "$w/onehot.csv"
python3 -B replay.py > "$w/robust.csv"
python3 -B profiles.py > "$w/profiles.csv"
python3 -B ambiguity.py > "$w/ambiguity.csv"
python3 -B dropout.py > "$w/dropout.csv"
python3 -B strengthen.py > "$w/strengthen.txt"
for file in corners.csv positive.csv onehot.csv replay.csv robust.csv profiles.csv ambiguity.csv dropout.csv strengthen.csv strengthen.txt
do
    cmp "$file" "$w/$file"
done

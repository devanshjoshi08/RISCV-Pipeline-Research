#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
# Control the receiver's response only, leave all other ordering untouched.
sed -e 's/"stlr %0,\[\%1\]"::"r"(x)/"str %0,[%1]"::"r"(x)/' hinge/quiet.cc >hinge/relaxed.cc
diff -u hinge/quiet.cc hinge/relaxed.cc || true
grep -q 'str %0,\[%1\]' hinge/relaxed.cc
sh hinge/build.sh relaxed
for seed in 911123 68417;do
  scratch/hinge/relaxed 10 "$seed" >"hinge/relaxed$seed.csv"
done
python3 -B hinge/quiet.py hinge/relaxed*.csv >hinge/relaxed.txt
head -20 hinge/relaxed.txt

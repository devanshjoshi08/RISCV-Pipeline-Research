#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
sed -e 's/ack=req+384/ack=req+391/' -e 's/(j.layout?8:1)/(j.layout?1:-1)/' -e 's/j.layout?64:8/j.layout?64:8/' -e 's/0,16,32,48,64,80,96,112,128,144,160,176,192,208,224,240,256,272,288,304,320,352,384/0,16,32,48,64,96,192,256,320/' hinge/third.cc >hinge/flip.cc
sh hinge/build.sh flip
# gap output column encodes class. 8 is −8 bytes, 64 is +8 bytes.
for s in 77392 85192;do
 scratch/hinge/flip 8 "$s" >"hinge/flip$s.csv"
done
python3 -B hinge/third_table.py hinge/flip[0-9]*.csv >hinge/flip.txt
grep -E 'pair (0|480) (216|240) (read|own|L1) 0 ' hinge/flip.txt

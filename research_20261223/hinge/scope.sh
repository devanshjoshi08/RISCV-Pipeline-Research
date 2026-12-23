#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
sed -e 's/0,128,192,224,256,280,296,304,312,320,328,336,344,352,360,368,376,384,392,400,408,416,424,432,440,448/288,320,336,360,376,384,400,416,432,448/' -e 's/0,144,192,216,240,256/144,192,232/' -e 's/ack=req+256/ack=req+256+atoi(argv[3])/' -e 's/argc==3/argc==4/' -e 's/,%s,%.5f/,%s,%.5f/' hinge/pulse.cc >hinge/scope.cc
sh hinge/build.sh scope
for off in 0 1 4 7 8 15;do
 scratch/hinge/scope 9 "$((59896+off))" "$off" >"hinge/scope$off.csv"
 python3 -B hinge/pulse_table.py "hinge/scope$off.csv" >"hinge/scope$off.txt"
 echo "$off"
 sed -n '20,24p' "hinge/scope$off.txt"
done

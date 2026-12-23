#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p .work
c++ -std=c++20 -O3 -DUNDO_CONTROL undo.cc -lz -o .work/undo_control
printf '%s\n' 'case,slots,live,small,other_possible,dictionary,ea_valid,store_valid,ea_extra,same_high,same_extra,ref,fill,full,peak' > .work/undo_control.csv
for f in compress fp infra int media web
do
  .work/undo_control "../scratch/traces/cbp/${f}_0_0.gz" "${SIMROOT:-/tmp/tc-slices.EDxG2BWK}/modern/pipA/a_${f}/timing.bin" "a_${f}" >> .work/undo_control.csv
done

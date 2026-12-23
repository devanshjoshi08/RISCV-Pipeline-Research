#!/bin/sh
set -eu
cd "$(dirname "$0")"/..
CXX=${CXX:-clang++}
"$CXX" -std=c++20 -O3 -Wall -Wextra eligibility/replay.cc -o eligibility/replay.tmp
./eligibility/replay.tmp > eligibility/replay.csv.tmp
mv eligibility/replay.csv.tmp eligibility/replay.csv
"$CXX" -std=c++20 -O3 -fwrapv -Deval_reference -DTRACK_RANDOM -I../scratch/eligible -I../stability eligibility/tage.cc -o eligibility/tage.tmp
{
  echo 'policy,scenario,fixed,events,hits,hidden,missing,eligible,tag_only,hit_errors,same_pc_hit_errors,direction_errors,saved_total,unfinished_exact'
  for mode in 0 1 2 3 4 5; do ./eligibility/tage.tmp "$mode" 0 0; done
  for scenario in 0 1 2 3 4 5 6 7; do
      for mode in 0 2; do ./eligibility/tage.tmp "$mode" "$scenario" 1; done
  done
} > eligibility/tage.csv.tmp
mv eligibility/tage.csv.tmp eligibility/tage.csv
python3 eligibility/validate.py

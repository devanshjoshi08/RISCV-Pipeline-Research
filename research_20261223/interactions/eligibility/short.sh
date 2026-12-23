#!/bin/sh
set -eu
cd "$(dirname "$0")"/..
CXX=${CXX:-clang++}
"$CXX" -std=c++20 -O3 -fwrapv -Deval_reference -DTRACK_RANDOM -I../scratch/eligible -I../stability eligibility/short.cc -o eligibility/short.tmp
{
 echo 'policy,metric,value'
 ./eligibility/short.tmp 9
 ./eligibility/short.tmp 10
} > eligibility/short.csv.tmp
mv eligibility/short.csv.tmp eligibility/short.csv

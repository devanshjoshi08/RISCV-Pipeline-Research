#!/bin/sh
# Execute from audit/. First 12 passive cases already recorded in rank_pilot.csv.
set -eu
pilot='compress_0_0 int_0_0 media_0_0 web_0_0 compress_0_1 int_0_1 fp_0_0 infra_0_0 compress_1_0 int_1_0 media_1_0 web_1_0'
new='compress_2_0 int_2_0 media_2_0 web_2_0 fp_2_0 infra_2_0 fp_1_0 infra_1_0'
python3 -B delta_probe.py --rank --profiles pip --entries 256 --windows $new --lag 2 >rank_holdout.csv 2>rank_holdout.log
python3 -B delta_probe.py --rank --profiles pip --entries 256 --windows $pilot $new --lag 2 --live fresh >rank_active.csv 2>rank_active.log

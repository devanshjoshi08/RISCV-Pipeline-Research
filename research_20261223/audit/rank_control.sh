#!/bin/sh
# Direct-gap and deterministic activation controls. Use a new stream directory.
set -eu
domain='web_0_0 web_1_0 web_2_0 compress_0_0 int_0_0 compress_0_1 int_0_1 media_0_0'
python3 -B delta_probe.py --profiles pip --entries 256 --lag 2 --trajectory --stream "${1:-pip_streams}" --windows $domain >rank_repeat.csv 2>rank_repeat.log
python3 -B delta_probe.py --profiles pip --entries 256 --lag 2 --trajectory --roi-only --live fresh --windows $domain >rank_roi.csv 2>rank_roi.log

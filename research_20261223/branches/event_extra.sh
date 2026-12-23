set -eu
python3 event_stage.py
python3 event_confirm.py
python3 event_run.py --exe temp/event/event --start 0 --stop 5 --label vary --vary-native --match '^(compress|int|web)' cbp0_0
for kind in keyed vary; do
 if [ "$kind" = vary ]; then
    options="--vary-native --start 0"
 else
    options=""
 fi
 python3 event_run.py --exe temp/event/event --stop 5 --label "$kind" $options --warmup 500000 --match '^(renaissance-finagle-chirper|723.llvm_r.sp1)$' server spec26
 python3 event_run.py --exe temp/event/event --stop 5 --label "$kind" $options --warmup 500000 --match '^charlie$' gtrace_v2
done

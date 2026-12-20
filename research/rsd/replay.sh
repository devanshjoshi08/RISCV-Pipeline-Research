#!/usr/bin/env bash
# All transient output goes to new directories. Keep the archived data read-only.
set -euo pipefail
cd "$(dirname "$0")"
export JOBS="${JOBS:-5}"
upython=${UNICORN_PYTHON:-python3}
"$upython" -c 'import unicorn; print("Unicorn",unicorn.__version__)'
work=$(mktemp -d "${TMPDIR:-/tmp}/ooo-replay.XXXXXXXX")
echo "Working directory $work"
bash preliminary/reproduce.sh | tee "$work/reproduction.log"
base=$(head -1 "$work/reproduction.log" | sed 's/New build and logs will remain in //')
"$upython" -B audit/verify_repro.py "$base"
"$upython" workloads/run.py "$base/src/Processor" "$work/bench"
for f in runs.csv reference.csv evidence.txt; do cmp "$work/bench/$f" "workloads/$f"; done
"$upython" workloads/huffbench_loads.py "$work/bench" > "$work/loads.txt"
cmp workloads/huffbench_loads.txt "$work/loads.txt"
run_phase() {
    local name=$1 core=$2 input=$3
    python3 experiments/run.py "$name" "$core" "$base" "$work/$name" "$input"
    for f in summary.csv calls.csv; do cmp "$work/$name/$f" "experiments/$name/$f"; done
}
TAG_SOURCE=tagged-initial.svh bash experiments/build.sh "$work/initial"
run_phase E1 "$work/initial" "$work/bench"
"$upython" -B audit/verify_e1.py "$base" "$work/E1"
python3 workloads/suppress.py "$work/initial/Processor" "$work/bench"
cmp workloads/suppress.csv "$work/bench/suppress/suppress.csv"
for phase in E3 E4; do run_phase "$phase" "$work/initial" "$work/bench"; done
"$upython" experiments/seeds.py "$base/r24/sort_24.rom" "$work/refs"
cmp experiments/seeds.csv "$work/refs/seeds.csv"
run_phase E5 "$work/initial" "$work/refs"
bash experiments/build.sh "$work/v2"
for phase in corrected E6; do run_phase "$phase" "$work/v2" "$work/bench"; done
EVENTS=1 bash experiments/build.sh "$work/events"
python3 experiments/events.py "$work/events" "$base/r24" "$work/E7"
python3 -B audit/verify_e7.py "$work/E7"
GATED=1 bash experiments/build.sh "$work/gated"
run_phase E8 "$work/gated" "$work/bench"
python3 -B audit/e8_check.py "$work/E8" "$base"
cmp audit/e8_comparisons.csv "$work/E8/e8_comparisons.csv"
bash experiments/layout.sh "$work/gated" "$base" "$work/bench" "$work/layout"
for pad in 4 64 256; do
    cmp "$work/layout/pad$pad/reference.csv" "experiments/E9/$pad/reference.csv"
    for f in calls.csv summary.csv; do cmp "$work/layout/cases$pad/$f" "experiments/E9/$pad/$f"; done
done
python3 -B audit/verify_e9.py "$work/layout" "$work/bench"
JUMPS=1 bash experiments/build.sh "$work/jumps"
python3 experiments/jump_runs.py "$work/jumps" "$work/bench" "$work/layout" "$work/jump-runs"
cmp "$work/jump-runs/jump.csv" experiments/jump.csv
JUMPS=1 LANES=1 bash experiments/build.sh "$work/lanes"
python3 experiments/jump_runs.py "$work/lanes" "$work/bench" "$work/layout" "$work/lane-runs" --lanes
cmp "$work/lane-runs/lane.csv" experiments/lane.csv
PLAIN=1 bash experiments/build.sh "$work/plain"
python3 experiments/plain.py "$work/plain" "$base/r24" "$work/bench" "$work/standalone" "$work/E8"
echo "Reproduction complete in $work"

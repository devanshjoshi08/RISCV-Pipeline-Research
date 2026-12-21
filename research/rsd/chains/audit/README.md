# Independent native timing audit

All 12 exposed CBP windows passed the arithmetic checks against the archived native simulator. Every one of the 74,257 measured missed-conditionals rows and all 16,015 expensive events agree field by field across `events`, `loads` and `path`. The [pooled report](report.txt) covers 31,943,584 dynamic pieces, including warm-up. The [integer example](reports/a_int.txt) preserves input hashes and all per-epoch checks.

**A separate scheduler defect affects interpretation.** Demand issues exceed 16 ALUs in 850 ticks and eight load/store lanes in 504 ticks across the full runs. Excess demand totals 4,320 ALU and 1,204 memory issues. For example, a_int tick 3856 has 12 recorded memory issues, including pieces 449, 452, 457, 458, 550, 553, 558, 559, 651, 654, 659 and 660 in one-based order. In the native simulator, resource_schedule.cc copies old slots by storage index when growing a circular structure whose indices depend on depth. Its mask in resource_schedule.h also presumes power-of-two depth while growth occurs in increments of 256. See [calendar sensitivity](../scheduler/PLAN.md).

We compared each observed issue against the earliest free demand lane, retaining earlier pieces' **actual** issue times. Prefetches can take unused slots only through current fetch, before the earliest issue of the next piece. Earlier free capacity and overbook are counted separately. At least one directly flagged piece occurs in 344 expensive cones. Upstream schedule and cache effects could propagate far beyond those cones. Native replay is conditional on observed lane waits.

## Independent arithmetic

* All simulator logs equal the archived stock bytes. All per-epoch counts, elapsed times and wrong-path charges match, including the zero-instruction tails. All 3,464,010 conditional piece numbers, PCs, prediction ticks, predictions and outcomes agree with the separately collected teacher labels. Execution callbacks match for branches completing by last fetch. The 150 later completions have a zero callback field in the teacher and all are correctly predicted. The simulator still records scheduled execution in timing.bin.
* Reconstruct operand readiness from the last writer of every source, ignoring constant register 65 and invalid 255. All pieces agree even with separate source-B and C checks. There was no register-A-zero case with a real B/C source on these windows. Check fixed non-load service times and the minimum load latency. Cache return times, fetches and waits remain observations.
* The checker recomputes every slice and latest-input chain, doing retrospective byte-store lookups for reuse. It marks terminal loads by propagating reachability over paths without earlier loads in reverse dynamic order. A shared vertex qualifies if any such path reaches it.
* Instead of replaying absolute ready, issue and execute times, propagate **advances** over the DAG in dynamic order. For a piece with native ready R, fetch F, issue I and finish X, take the minimum of R−F−10 and R−X(parent)+advance(parent) over all parents. A parent finished by the decision D has zero advance. The unmodified gain g is zero everywhere without intervention. A selected load increases g to max(g, min(X−D−4, g+X−I−4)). The priority variant removes at most the ALU or branch wait I−R and only the part after D. This reproduces all reported single, latest, oldest, terminal, internal, all-load, greedy and priority savings.
* Path column five counts 42,016 eligible loads. There are 111,018 dynamic load vertices across the cones, 50,722 terminal and 21,421 both terminal and eligible. We tested every load singly, including the ineligible cases. Greedy uses the youngest best single, even when every single saves zero. An additional exhaustive comparison for cones with at most 24 candidates found 302 cases where greedy falls short, totaling 29,985 ticks. This extra check skips 168 large web cases. The actual greedy computation is checked everywhere.

These are local register-path sensitivities. They omit store-to-load dependences, resource reassignment, wrong-path work and altered fetch feedback. The load cap can alter a request already issued before the decision and assumes ideal data delivery even on a miss. The frontier room statistic can overlap its bounded ALU work with the last load regardless of serial dependences. Across all measured wrong branches the wrong-path charge exceeds prediction-to-execution age by 843 ticks, with zero excess among expensive cases. None of these local deltas are a direct change in total cycles.

## Reproduction

Run `python3 -B check.py` here for offline report consistency against stock logs. Full replay needs the original `timing.bin`, `events`, `path`, `loads` and `sim.log` from the native [frontier](../frontier/) instrument, [load records](../loads/input.cc) and [path evaluator](../leverage/path.cc), plus the [teacher labels](../../horizon/teacher/collect.py). The script uses only the Python standard library. To compare regenerated reports without changing them, use the external native window and label directories.

```sh
for d in "$PILOT"/*; do
  key=${d##*/}
  python3 -B audit.py "$d" "$LABELS/$key/labels.bin" | diff -u "reports/$key.txt" -
done
```

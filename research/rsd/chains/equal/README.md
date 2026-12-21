# Does the equal-count oracle comparison depend on the calendar defect?

The prior [matched schedules](../../horizon/cost/equal/README.md) retain their aggregate result under the [resource calendar repair](../scheduler/PLAN.md). We reran both interventions on all 12 exposed windows after replacing only the reservation-array resize logic. Each policy retained its exact prior set of 316,161 selected dynamic branch ordinals. Both used a perfect direction on selected predictions.

| Cohort | Original cycle change | Repaired cycle change | Original extra misses | Repaired extra misses |
|---|---:|---:|---:|---:|
| All | −46,907 (−0.614%) | −46,000 (−0.602%) | +494 | +591 |
| Excluding web | −39,878 (−0.676%) | −37,068 (−0.628%) | +415 | +509 |
| A | −26,437 (−0.679%) | −26,254 (−0.674%) | +127 | +153 |
| B | −20,470 (−0.546%) | −19,746 (−0.526%) | +367 | +438 |
| A excluding web | −20,485 (−0.696%) | −21,253 (−0.722%) | +176 | +165 |
| B excluding web | −19,393 (−0.655%) | −15,815 (−0.534%) | +239 | +344 |

Differences are duration-ranked minus miss-count-ranked. The repaired simulator measured 7,598,957 versus 7,644,957 post-warm cycles, with 59,285 versus 58,694 direction errors. Dropping the zero-instruction timing tails changes the difference to −46,211 cycles. Four pooled categories still clear the 0.25% reduction threshold. Infrastructure barely qualifies at 0.25594%. **Compression reverses sign**, from −1,354 to +609 cycles. The two compression members change by +680 and −71 cycles in the repaired experiment. Integer and media account for 35,512 of the 46,000-cycle difference. See [all pairs](runs.csv) and [aggregates](summary.csv).

This is a post hoc diagnostic of assignment sensitivity. Ranking still uses the earlier native run, with future block volumes and hindsight site information. The simulator forces selected directions and updates predictor state, so corrections need not be equal in count. The earlier reference B/C operand guards remain unchanged to isolate the calendar. These related windows give no deployable speedup estimate or independent validation.

## Checks and reproduction

Run `python3 -B check.py` in this folder. The checker compares all 24 repaired logs in `evidence.json.xz` to all 24 previous logs, verifies the archived trace and schedule hashes against the earlier manifests, checks identical warm-up within each calendar, checks equal count, number of branches, epoch lengths and FP ties, and reproduces both CSVs. The prior [checker](../../horizon/cost/equal/check.py) independently checks block counts and selected prefixes. Logs alone cannot authenticate schedules. The run script verifies complete schedule file hashes before use, and the intervention binary checks sequence numbers, PCs and outcomes against each trace.

The run needs the original `IDEAL` source and schedules prepared by [horizon/cost/run.py](../../horizon/cost/run.py), plus both sets of gzip windows. An original build is copied into fresh scratch, excluding previous objects. The shared rebuild script recompiles all objects and the runner asserts that only `lib/resource_schedule.cc` changed among source files. It reconstructs the equal-count schedules from archived matched flags, checks both original and matched file digests, and launches two workers. The final command refreshes evidence and CSVs.

```sh
out=$(mktemp -d /tmp/tc-equal-fixed.XXXXXXXX)
python3 -B run.py "$IDEAL" "$out/work" "$EARLY" "$LATE"
python3 -B check.py --write "$out/work"
```

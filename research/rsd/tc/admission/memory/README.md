# When a more accurate history costs cycles

A pair of ordinary RSD runs changes the history word while leaving the branch table and the memory learner identical. Changing the direction stream can still change what the memory predictor learns. One load can wait for older stores on later visits, long after a single ordering violation. The effect can outweigh the saved branch recoveries.

## One fully crossed test

The GSM decoder has a branch at 0x2034 followed by a halfword load at 0x2038. The [independent hardware replay](../../transfer/rtl/README.md) found that P12 distinguished three positions in a period-six sequence that had identical raw histories. This site accounts for 3,111 of the 3,346 direction errors saved on GSM with compact TAGE.

RSD indexes its memory-dependence table with bits 11 through 2 of the load PC. The load maps to index 14. The learner sets its one-bit entry when a conflicting load is reported. Native learning does not clear it before reset. The injection experiment prevents natural writes to that one bit and injects a single write once the committed instruction count reaches 536,517. The write takes the ordinary port and defers if busy. All six injected runs reached the specified count at their actual write. Equal instruction counts need not identify identical cycles or machine states.

| Table holding the direction predictor | Normal learning | Block writes at 14 | Set 14 at the same count | Block unused 15 | Rotating clear |
|---|---:|---:|---:|---:|---:|
| Compact TAGE | +1.301% | −5.864% | −5.254% | +1.301% | −6.156% |
| Three-way loop | −7.387% | −0.268% | −0.254% | −7.387% | −1.750% |
| Four-way loop | +3.794% | −0.294% | −0.254% | +3.794% | −0.500% |

Rows compare P12 cycles with raw under the same named policy. Negative favors P12. [Cycle and error data](intervention.csv) · [Original intervention](PLAN.md) · [Extension to loop controls](LOOPS.md) · [Prior studies and qualifications](related.md).

Only the P12 arm sets 14 natively under compact TAGE and the four-way loop design. Under the three-way design only raw sets it. Within compact TAGE, injection compared with suppression adds 60,437 cycles on raw and 62,614 on P12. A native comparison exposes P12 to a long wait that raw avoids. The three-way result exaggerates P12's benefit in the opposite direction. Even for the same history, intervening can alter subsequent memory and branch training. These effects belong to the whole paired intervention. There is no constant cost per misprediction, and a forced bit at an application-specific count is a diagnostic rather than a proposed processor optimization.

## Checks outside the decoder

[All 90 paired logs](divergence.csv) and the [coverage audit](divergence.md) distinguish states known to differ, known to agree at the end, and unresolved due to the event cap. The [population test](SWEEP.md) applies the existing rotating-clear policy to all 45 programs. It changes more than the selected instruction and therefore answers a different question.

## Reproduction

Run in tc after [rebuilding the ordinary studies](../REPRODUCE.md). Use separate scratch directories for regenerated simulation data. The archive operations write beside the scripts when the archive does not already exist. Check the prepared binaries against the reference manifests before running.

```sh
bash admission/memory/run.sh "$w" "$transfer"
bash admission/memory/loops.sh "$w" "$transfer"
bash admission/memory/sweep.sh "$w" "$old" "$extra" "$extended" "$unseen" "$fresh" "$transfer"
for name in gsm loopgsm rotate; do
    python3 -B admission/memory/check.py "$name" "$w" | cmp "admission/memory/$name.csv" -
done
python3 -B admission/memory/effects.py intervention | cmp admission/memory/intervention.csv -
python3 -B admission/memory/effects.py sensitivity | cmp admission/memory/sensitivity.csv -
```

# Nine unseen programs on SoomRV

The [selection](../newapps/SELECTION.md) and [comparison plan](PLAN.md) were recorded before the RTL results. All nine eligible programs passed instruction, destination, target-event and direction checks in 11 configurations, including a separate native anchor. The [independent scorer](../independent/README.md) reconciled all 99 runs, 601 static conditional sites and 20 planned contrasts. The tenth program exceeded the two-million-instruction admission limit before any predictor experiment.

| Candidate relative to comparator | Cycles | Faster / equal / slower | Median | Change in direction errors |
|---|---:|---:|---:|---:|
| Joint vs native | −0.419% | 4 / 0 / 5 | +0.046% | −375 |
| Exit-only vs native | −0.512% | 6 / 1 / 2 | −0.199% | −1,221 |
| Full loop vs native | −0.541% | 6 / 1 / 2 | −0.197% | −1,322 |
| Joint vs full loop | +0.123% | 3 / 0 / 6 | +0.249% | +947 |
| Joint with exit-only vs raw with exit-only | −0.348% | 5 / 0 / 4 | −0.008% | −499 |
| Joint with full loop vs raw with full loop | −0.430% | 6 / 0 / 3 | −0.181% | −588 |

[Results](results.csv) · [All contrasts](summary.csv) · [Saved packet corrections and regressions](counts.csv) · [Influence](../independent/influence.csv)

The last contrast remains favorable after omitting any one or two programs. The seven libraries average −0.560%, the two DSP programs +0.025%. The [45 previously exposed applications](../loop/README.md) give much weaker evidence. Joint with full loop trails raw with full loop on 25 of those 45. Standalone joint versus full loop changes sign without FFT on the nine. At one initialization branch alone the dedicated loop predictor saves 1,021 errors. Attribution by [dynamic source region](../independent/attribution.csv) shows why the whole-program answer is a poor proxy for kernel behavior. The simulations do not isolate kernel cycles.

The [COBS experiment](../cobs/README.md) traces the largest gain. [Perturbing only data](../perturb/README.md) reverses its direction on four alternative text fixtures. The nine-program average is evidence for a configuration and these inputs. Treating later adjustments as fresh holdout evidence would overstate it.

## Reproduction

Follow the [new input build](../newapps/README.md), the [core build](../core/README.md) and the [guarded loop build](../loop/README.md). NINE names the nine-program batch. Use fresh output directories and absolute paths.

```bash
mkdir "$Z/valid" "$Z/packed"
python3 -B ../core/grid.py "$Z/native" "$NINE" "$Z/valid/anchors" --new-inputs --native
python3 -B ../core/grid.py "$Z/normal" "$NINE" "$Z/valid/grid" --new-inputs
python3 -B ../core/grid.py "$Z/v10" "$NINE" "$Z/valid/guard" --new-inputs --loop
python3 -B verify.py pack "$Z/valid" "$Z/packed"
for t in summary results counts; do python3 -B verify.py "$t" | cmp - "$t.csv"; done
```

The last line reads the tracked archives. Fresh replay can be compared member by member against native.tar.xz, sim.tar.xz and guard.tar.xz.

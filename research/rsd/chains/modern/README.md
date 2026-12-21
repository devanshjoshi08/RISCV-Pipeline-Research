# Separating correct training from an architectural improvement

[Baseline provenance](../BASELINES.md) · [Prior work](PRIOR.md) · [Preliminary plan](PLAN.md) · [Callback controls](CONTROLS.md) · [Identity audit](audit/README.md) · [Portability](portability/README.md)

**Result.** Matching the perceptron's training record to the executing branch improves on the released implementation in this build. The difference nearly disappears when comparing two implementations that both pair feedback correctly. This removes a tempting but invalid performance baseline. There is no claimed improvement over correctly implemented modern predictors.

## What was compared

| Code | Prediction and training rule | Pilot errors | Pilot cycles | Reserved errors | Reserved cycles |
|---|---|---:|---:|---:|---:|
| small | Original 64 KiB TAGE-SC-L | 74,277 | 7,990,090 | 69,451 | 5,579,203 |
| large | Distributed 192 KB TAGE-SC-L configuration | 73,072 | 7,977,144 | 68,317 | 5,553,424 |
| pip | [Mose et al.](https://www.cl.cam.ac.uk/~tmj32/papers/docs/mose25-cbp.pdf), released code | 66,919 | 7,958,041 | 68,548 | 5,569,120 |
| key | PIP with per-branch update identity | 65,854 | 7,929,714 | 67,699 | 5,548,670 |
| base | PIP idioms disabled, original FIFO | 74,710 | 8,039,205 | 69,406 | 5,579,375 |
| both | Idioms disabled, per-branch update identity | 73,378 | 7,995,585 | 68,636 | 5,561,561 |
| retire | Idioms disabled, checked retirement FIFO | 73,402 | 7,999,541 | 68,634 | 5,557,975 |
| mpp | Smaller perceptron-only diagnostic | 95,238 | 8,396,670 | 83,441 | 5,858,196 |

Only the first three are source configurations. The other five are local experiments. The large header reports 1,559,831 bits. The release prints components totaling 1,572,116 bits, including a 1,048,813-bit TAGE component consistent with its appendix. Contest accounting omits important dynamic metadata. There is no equality of total hardware, implementation latency or port count. [Window runs](runs.csv), [pairs](pairs.csv), [aggregate ratios](summary.csv) and [callback timing](training.csv) include every tested region. Ratios use a geometric mean of paired cycles. The table above shows sums, including the last drain.

### Why the control changes the conclusion

* On this engine `onBranchCommit` is reached from the execute callback. FIFO order is not execution order. The [one-window observer](audit/README.md) found 268,503 of 293,144 post-warm callbacks consumed another dynamic ID. Of 172,095 training attempts, 160,606 used a vector differing in at least one [physical magnitude row](audit/physical/README.md). This result describes this archive and engine. It does not assess the workshop evaluation.
* The [dynamic key](factor.py) reduced pooled cycles by 28,327 and 20,450 against the original, winning 11/12 and 5/6 windows. Disabling the idiom path, whose speculative callback consumes the resolved direction, left gains of 43,620 and 17,814. This control avoids that source of ambiguity. The keyed idiom-disabled build still lost 18,441 and 8,137 cycles to large TAGE-SC-L.
* The [verified FIFO](order.py) moves perceptron and arbiter updates to retirement while keeping TAGE on execution. Checks require the expected oldest dynamic branch, PC and direction. The execution observer also reproduced the full keyed timing digests. Retirement costs 3,956 cycles in the pilot and saves 3,586 on the other six. Neither meets the [timing threshold](ORDER.md). [Full table](timing.csv). Pending tail entries receive no fabricated training.
* [Shift sanitization](portability/README.md) found three out-of-range shift locations on the first integer window. Explicit-width alternatives move measured errors in opposite directions. Results above preserve the original expressions except that mpp widens the acyclic shifts and never calls TAGE prediction. Keep compiler and source configuration with any reported number. [Live capacity tests](../records/README.md) separately fix both shifts.

### How independent are the remaining mistakes?

In the keyed idiom-disabled triple, **88.3% and 83.0%** of the small predictor's expensive-miss charges fall on dynamic branches missed by all three. To qualify, a branch must be late for the reference under consideration. The other two need only miss it. [All four triples](decisions.csv) containing an ensemble pass the planned 60% test pooled and in four categories for every reference. All have TAGE components.

The [perceptron-only test](FAMILY.md) instead uses its own predictions as the vote history, consistent positive-score threshold and no TAGE disagreement extension. The uncalled components' initial size printout does not describe its active storage. Overlap from the small reference falls to **82.4% and 73.3%**. The [paired relocation control](STRATA.md) places the two larger or alternative models' joint miss indicator uniformly within each window, PC, actual outcome and 65,536-instruction phase. Expected exposure is 48.0% and 37.3%. The excess remains over ten percentage points [after every category omission](sensitivity.csv). However, the standalone model has many extra errors. Only three categories pass the fixed threshold from its perspective in either cohort. The independent-family test therefore fails breadth. These percentages are overlap, never recoverable performance.

[All overlap rows](overlap.csv) · [Conditional counts](strata.csv) · [Stratified totals](conditional.csv). The compressed blocks store one integer row per stratum, including its multiplicity, late charge, small and large error counts and the alternative, joint and shared charge counts. `phase=0` removes the phase boundary. `constant` counts charge where the paired error indicator never varies. `singleton` identifies charge with no other eligible instance. No IID assumption, confidence interval or inferential test is claimed.

## Reproduce

Use a disposable copy. Follow [the main build](../README.md) through corrected runs, then from the same directory set `archive` to the [Cambridge tarball](https://api.repository.cam.ac.uk/server/api/core/bitstreams/6b6178c8-19eb-4a0c-b2e8-fe1e0bc522e9/content). The build checks its SHA-256, preserves PIP sources externally and skips non-source AppleDouble metadata in the archive. An initial build accidentally included these sidecars and failed before PIP ran. The source uses C++17 with optimizations. Only the PIP predictor translation units receive the release NDEBUG flag. The simulator keeps its assertions enabled.

```sh
set -eu
mkdir "$q/modern"
python3 -B modern/build.py "$q/calendar" "$archive" "$q/m2"
python3 -B modern/factor.py "$q/m2"
python3 -B modern/order.py "$q/m2"
python3 -B modern/family.py "$q/m2"
for name in large pip key base both retire execute mpp; do
  python3 -B frontier/run.py "$q/m2/$name" "$q/modern/${name}A" "$win" "$later"
  python3 -B frontier/run.py "$q/m2/$name" "$q/modern/${name}B" "$unseen"
done
python3 -B modern/gather.py "$q"
python3 -B modern/check.py --write
python3 -B modern/timing.py --write "$q"
python3 -B modern/strata.py --write "$q"
python3 -B modern/sensitivity.py --write
```

The eight predictor archives store logs, SHA-256 timing digests, control counts and scored error tuples with architectural ordinal, PC, prediction-to-execution time and wrong-path charge. [Pairing](pair.cc) checks the PC, memory address and all packed instruction fields except the misprediction bit across the full instruction streams. `execute` is a separate identity observer of `both` and is validated by digest rather than stored twice. No benchmark binaries or raw timing streams are included.

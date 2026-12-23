# Coupling in fast warmup · 09:06 UTC

> **Superseded for performance interpretation.** The DPC4 Berti prefetcher in these runs can evaluate shifts outside the 64-bit range. Preserve these exact executable observations for diagnosis only. Use the [bounded replay](../valid/README.md) for comparisons involving data prefetch. No-prefetch and independent input checks are unaffected.

On Tango, changing 455 answers before the 500,000th instruction alters warmup duration by 20 cycles at exactly 500,007 retired in both runs. With all forecasts thereafter identical the detailed window differs by 15,767 cycles with prefetch, 203 without. The L1I prefetcher is null. DPC4 disregards the stall on a misprediction during warmup but a correctly predicted taken branch still ends its fetch group. Test whether this conditional fetch rule by itself transmits the change. This is distinct from the known limitations of fast warmup. See [ChampSim issue 690](https://github.com/ChampSim/ChampSim/issues/690) and [the specific original fetch logic](https://github.com/CMU-SAFARI/ChampSim/blob/6513c5c45212ca677a9f046a51f278a70b0360f0/src/ooo_cpu.cc#L154-L196).

1. Fix the sequence of all issued conditional directions from the native 20-bank baseline or 20-bank sketch, already recorded. Independently choose source A or B for answers before macro 500k and at/after 500k. Preserve every target lookup. Audit original ROI digests and phase boundary counts. Count fetch group breaks and check forced overrides.
2. On Tango first, hold detailed answers at B. Keep forecasts during warmup, swap only the stop rule to the other tape. Full ROI hashes should swap if this is the only channel. As a second intervention, stop after every actually taken conditional during fast warmup. Full ROI hashes should coincide. Do not use the neutral intervention as a substitute for a realistic timing warmup.
3. Repeat the crossed test on remaining four selected windows. Compare one cross-effect with the naturally occurring candidate gap. Use only statements about the sampled windows. Limit further testing until effects are understood. Potential additional controls include short prefetch training windows, timing-preserving warmup and per-event perturbation. Differences in warmed state may be legitimate in actual cores.

## Page assignment · 09:09 UTC

[ChampSim PR 666](https://github.com/ChampSim/ChampSim/pull/666) identifies allocation-order effects. The source linked by DPC4 still uses the original page queue. Log data and page-table frames at first allocation, including the initial reserved root, with current CPU cycle and fast phase. Preserve the 4,096-byte alignment and per-level key. Replay natural A (or B) assignments against both schedules while retaining native first-touch penalties and allocation events. Check identical ROI digest on the originating schedule. Pages requested only by the other schedule need new, noncolliding frames. Record any previously unseen key. A fixed map controls a source of feedback, without isolating all cache, translation or learning state.

## Diagnostic results

Swapping 184 stop decisions exchanges the original detailed outcomes exactly. Stopping on taken during warmup makes both equal. Of four other selected prefixes only Sierra changes in the corresponding crossover. Locking both mappings, including previously unobserved page-table keys, still leaves a gap dependent on which mapping is chosen. Neither mapping explains the entire result. The [bounds intervention](../valid/README.md) alone removes the large cycle difference despite differences in detailed events. This is a counterexample to interpreting a matched predictor crossover as evidence of a fundamental processor effect.

Run from the research directory after [frozen](../frozen/PLAN.md).

```sh
python3 -B warm/build_warm.py
python3 -B warm/trial.py
python3 -B warm/trial.py --tag cross --cases tango whiskey merced arizona sierra.a.3 --trials 100 010
python3 -B warm/build_frame.py
python3 -B warm/trial.py --tag frames_nat --frames --cases tango --trials 010 110
python3 -B warm/mapping.py --create
for x in a b; do
  python3 -B warm/trial.py --tag fixed_$x --frames --remap frames_nat_$x --trials 010 110
  python3 -B warm/mapping.py --tag fixed_$x
done
python3 -B warm/seal.py
for x in a b; do
  python3 -B warm/trial.py --tag closed_$x --frames --remap sealed_$x --trials 010 110
  python3 -B warm/mapping.py --tag closed_$x
done
python3 -B warm/assess.py
```

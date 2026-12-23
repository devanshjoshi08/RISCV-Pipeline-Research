# DPC4 prefetching with valid burst offsets

2026-12-23 09:19 UTC. This checkpoint supersedes prior timing numbers using DPC4's original Berti code. All files are local diagnostic copies, with the pinned DPC4 sources unchanged. The [scheduler correction](../correction/unscheduled.diff) remains in force.

## Falsification of the Tango finding

The [DPC4 Berti burst loop](https://github.com/CMU-SAFARI/ChampSim/blob/6513c5c45212ca677a9f046a51f278a70b0360f0/prefetcher/berti/berti.cc#L229-L272) continues as long as **either** offset may be in range. It tests both without checking each separately. A shift by −1 or 64 invokes undefined C++ behavior. A negative offset also contaminates the high bits of the constructed address. The [DPC3 description](https://dpc3.compas.cs.stonybrook.edu/pdfs/Berti.pdf) restricts bursts to previously referenced blocks of one page. A local [bounds change](bound.diff) preserves the order of valid candidates and rejects each out-of-range offset before a shift. It also guards the two directional variants. The [modulo variant](keep.diff) emulates observed arithmetic only, retaining invalid addresses. Both are counterfactuals, not author-endorsed corrections. The published text leaves zero-delta behavior unclear.

In the selected 1M-instruction Tango window, two warmup schedules differ only in 455 earlier conditional forecasts, producing 184 different stop choices. Both replay the identical detailed sequence. Clang with `-fsanitize=shift` on the prefetcher translation unit reports the first forward invalid shift by 64 and the first reverse one by −1. The executable reproduces both previous ROI digests. With bounds checks it reports neither shift. Both schedules now take **1,870,985 cycles**, though their timing fingerprints and ROI digests differ. [Records](shift.csv). The previously observed 15,767-cycle difference vanishes. This withdraws that result as evidence of a general architecture effect.

### Scope

The original [frozen replay](../frozen/PLAN.md) and [phase and mapping checks](../warm/PLAN.md) explain how one observed compilation propagated timing changes. Neither the alias issue, the scheduler guard nor the mapping order issue is new. Changing one component affects several others. No attribution to historical contest rankings, other simulators or hardware. The new guard only addresses this specific burst-mask arithmetic. Separate timestamp wrap and incomplete-trace issues can persist.

### Reproduce

Start at research_20261223 with the [guarded DPC4 build](../correction/RESULTS.md), [timed TAGE bridge](../timed/PLAN.md), native prediction logs, and [warm crossover](../warm/PLAN.md). Source preparation is unchanged. Skip any expensive reference panels already generated. Clang, Homebrew fmt and xz, and Python 3.15 were used.

```sh
python3 -B valid/build.py
python3 -B valid/check.py
python3 -B valid/build.py --mode bound --lane guard monitor ip timed20 timed19 frozen
python3 -B valid/revisit.py --modes raw byte identity full last
python3 -B timed/run_timing.py --bounded --tag bounded_native --mode 0 --jobs 1
python3 -B timed/run_timing.py --bounded --tag bounded_feedback --jobs 1
python3 -B timed/run_timing.py --bounded --tag bounded_bank --panels 19.0 19.9 --jobs 1
python3 -B timed/run_timing.py --bounded --tag bounded_control --panels 20.19 20.20 --jobs 1
```

After the earlier [branch timing controls](../correction/RESULTS.md) have generated their immutable no-prefetch rows, finish with the following commands.

```sh
python3 -B valid/resolution.py
python3 -B valid/summary.py all >valid/summary.txt
```

### Results with guarded offsets · 09:31 UTC

[Panel](graphs.csv) and [timing interventions](resolve.csv). The 74 new prefetch observations reuse unchanged controls. Each of the eight identity variants reproduces its raw ROI digest. Of 17 follow-up graph windows, nine increase the measured prefetch gain by more than a percentage point and one decreases it by more than a point. GMS triangle changes from 41.61% to 60.34% with the byte mapping. A separate interval changes from 45.46% to 63.44%. Releasing conditional misses on entry to dispatch shrinks those differences to 4.45 and 4.19 points. That idealization tests the contribution of waiting. It does not validate a realizable early predictor. Bypassing IP availability does not eliminate the effect. Ligra Triangle and CF retain large shifts even with both interventions. The source order of independent events, missing opcodes and older Pin register conventions restrict interpretation.

[Five selected branch windows](summary.txt) with actual execution feedback. Native 20-bank sketch saves 782 of 20,841 issued errors and +0.212% geomean IPC. Event-indexed choices give 734 of 20,805 and +0.243%. Removing a bank and adding the sketch yields +0.119% versus the original 20 banks, but removing the bank **alone** gives +0.226%. Adding the sketch to 19 banks costs 0.106% despite 711 fewer errors. The 20-bank sketch beats its simpler PC-only rival by just 101 issued errors and 0.079%, with a sign change on leave-one-out. Sierra's warmup overlap shifts slightly. These five short, selected prefixes give weak grounds to advance the sketch. Timer-origin sensitivity is another confound. No speedup claim.

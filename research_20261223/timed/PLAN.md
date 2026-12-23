# Beyond fixed feedback · 08:50 UTC

> **Superseded for performance interpretation.** The DPC4 Berti prefetcher in these runs can evaluate shifts outside the 64-bit range. Preserve these exact executable observations for diagnosis only. Use the [bounded replay](../valid/README.md) for comparisons involving data prefetch. No-prefetch and independent input checks are unaffected.

Test whether the ordered allocation sketch changes direction errors, branch recovery and elapsed cycles with dynamic fetch and execution feedback. Use the selected [DPC4 uniprocessor prefetch configurations](../correction/PROTOCOL.md), capacity guard and real BTB, replacing conditional direction only. The existing prediction experiments are already informed by all the candidate workloads. This is a model challenge, not an independent workload test. Do not use unverified LLBP register data. Gate on the DPC4 Google v2 corpus, whose file format is the 64-byte record. Verify single-stream identity, target classes, register interpretation and stack/IP forwarding assumptions. Benchmark labels do not imply independence.

Freeze an implementation screen on five windows spanning an easy static set, a high-gain Sierra, tango, a possible regression and an overlapping Google name. Use arizona, sierra.a.3, tango, whiskey and merced, 500k warmup and 1M detailed with lookahead. Primary test is the ordered three-bit sketch vs its own unmodified bank layout, paired event-index random generation, then charge at least the storage of the sketch and test against a reduced-capacity control. Validate with native random choices and simpler alternatives only for credible positive effects. Costs include forecast timing sensitivity and per-window regularity. Same labels at correct-path predictions in every arm. No claim about speculative hardware before realistic testing. A small error improvement that does not shorten execution will not be called a performance gain.

## Implementation and checks

[Bridge](bridge.cc) links the pinned CBP TAGE-SC-L to [the guarded DPC4 build](../correction/RESULTS.md). A fetch sees the combined conditional direction P OR always-taken. DPC4 handles the target and every other branch type, including their original predictor callbacks. The TAGE model advances other control transfers, uses known correct-path conditional outcomes to repair its history and queues training in order, waiting for execution completion plus 2 cycles and accepting at most one conditional update per cycle. The first 500k macros train immediately. Fast warmup extends beyond 500k fetches into the detailed ordinal window. Untrained updates at the end are left pending. The detailed decision window is ID [500000,1500000), while cycle counts are the simulator's retirement-based ROI of 1M to 1M+8 instructions. All 32-byte event traces record the forecast, outcome, BTB override, representative provider and alternate, completion and training times.

No wrong-path simulation, timing for a second table lookup, explicit in-flight metadata budget or queue-capacity stall is included. Up to 353 unresolved or queued predictions accumulate in the first closed-loop panel. The aggregate physical-bank charge is one of 20 high banks (2,048 entries × 18 bits, 36,864 bits) for an 11,072-bit logical sketch. Changing bank count also changes placement. This bounds the array bits conservatively, without guaranteeing timing, checkpoint storage or energy. Gate counts such as training operations include the warm period.

Sanity check on Tango with fixed 64-macro feedback and drain on prediction error reproduced **every one of 221,461** conditional events from the standalone reference in each arm, including provider and alternate predictions. Independently extracted conditional PC, ordinal and outcome match in every timed run. The warm overlap differs by one conditional on native Sierra. Baseline warm fetch count exceeded the candidate by two. This is one reason to split the phases in [frozen interventions](../frozen/PLAN.md).

## First results

Selected windows. [Pairwise detail](summary.txt). Arithmetic error totals, geometric mean of paired IPC ratios. Positive values mean fewer issued direction errors or faster execution. Wins use strict inequality and include a three-cycle improvement in Arizona. No inference of statistical significance.

| Comparison, five windows | Saved issued errors | IPC change | Windows faster |
|---|---:|---:|---:|
| key3 vs 20-bank, event-indexed | 726 / 20,788 | +0.225% | 4 |
| 19-bank control vs 20-bank | 39 / 20,788 | −0.043% | 2 |
| 19-bank key3 vs 20-bank | 726 / 20,788 | +0.077% | 2 |
| 19-bank key3 vs 19-bank | 687 / 20,749 | +0.119% | 4 |
| PC-only pc3 vs 20-bank | 611 / 20,788 | +0.109% | 2 |
| Same-label control vs 20-bank | 20 / 20,788 | −0.097% | 1 |
| key3 vs 20-bank, native random choices | 752 / 20,878 | +0.015% | 4 |

The identical number 726 in two rows is a coincidence. The per-workload changes differ. Removing one workload at a time gives −0.042% to +0.143% for the bank-charged variant and −0.037% to +0.166% for the native generator with all banks. This is weak performance evidence. No justification for implementation escalation here.

## Reproduce

Prepare [the DPC4 guarded monitor](../correction/RESULTS.md), [input streams](../inputs/README.md), [CBP reference](../stability/README.md) and [witness controls](../witness/design.md). Work in research_20261223.

```sh
python3 -B timed/compose.py
python3 -B timed/run_timing.py --tag verify --cases tango --fixed
python3 -B timed/run_timing.py --tag feedback
python3 -B timed/run_timing.py --tag bank --panels 19.0 19.9
python3 -B timed/run_timing.py --tag native --mode 0
python3 -B timed/run_timing.py --tag control --panels 20.19 20.20
python3 -B timed/report.py bank native control
```

# Branch history research dashboard

**Hold the IEEE Transactions on Computers submission.** The proof survived independent review. The proposed encoding has yet to show a reliable throughput improvement over a dedicated loop predictor. No manuscript has been started.

[Compare 62 programs on SoomRV](second/results.html) · [Experiment report](second/README.md) · [45 RSD programs](results.html) · [Decision](DECISION.md) · [Ledger](LOG.md) · [Reproduction](README.md)

## Current decision

| Test | Finding |
|---|---|
| [Independent confirmation](second/independent/BLIND.md) | On eight new programs, the literal readout with full loop override saved 0.01787% cycles vs its matched control. It used 0.09093% more than exit-only raw and 0.04828% more than native TAGE. |
| [Simpler control](second/threshold/README.md) | On those eight a fixed mask with no measure of duration saved 0.01977% against full-loop raw. All later comparisons on this set are exploratory. |
| [Exact correction](second/independent/TAG_BOUND.md) | Changing two tag bits suffices to separate 4,096 periodic templates at 32 capped ages at one fetch address. One bit is insufficient. The result concerns key generation. |
| [Processor test](second/spread/README.md) | Both mathematically complete repairs cost more cycles than literal under full loop override in all three cohorts. |
| [Training census](second/census/README.md) | Of 11,868 observed contexts across 62 programs, just four pairs still merged under literal at the same address. None had conflicting outcomes. |
| [External predictor](second/reference/README.md) | Both readouts took slightly more cycles across 12 TAGE-SC-L trace windows with a different history stream. |
| [Implementation](second/spreadcost/README.md) | Mapped Complete read logic takes 1,096.69 ps against 606.29 ps raw. Neither is a full processor period. |

**Open work.** A new performance case requires an independent application population with measurable harmful collisions, plus routed, matched implementations. [Related work](second/review/SPREAD.md) already covers joint index and tag bijectivity. Priority for the narrow repair remains open. The experiments and failed hypotheses are archived. Avoid tuning a new selector on these exposed programs.

## Earlier results on RSD

A 30-bit word preserves the 29 newest inputs to the history updater and a capped measure of repetition through 157 under the [specified reset and recovery contract](theory/README.md). P12 covers period 12 and its divisors. Speculation, filtering and repair change the input stream. A claim of exact retired history would be incorrect.

The [hardware replay](transfer/rtl/README.md) shows a real branch in a GSM decoder where identical raw histories precede different decisions. P12 distinguishes positions 35, 41 and 47 in a period-six pattern. The branch accounts for 3,111 fewer misses. Across that program P12 saves 3,346 misses but uses 11,417 additional cycles.

[One learned memory entry](admission/memory/README.md) reverses the comparison. With compact TAGE, P12 costs 1.30% more cycles under native learning, saves 5.86% when both arms block that entry and saves 5.25% when both set it. [Tracing the conflict](admission/memory/trigger/README.md) identifies a load and an older store to the same halfword. Two of nine [other selected cases](admission/memory/single/README.md) change ranking under at least one intervention. These selected cases cannot estimate population prevalence.

## Performance at equal logical storage

Program-weighted geometric mean cycle change at fixed clock. Negative favors P12. Both table designs in each comparison get 4,096 bits and equal history widths. The first 26 informed development. The next 11 were new for P12. The last eight were held out for the two training changes.

| P12 candidate and raw comparator | First 26 | Next 11 | Last 8 |
|---|---:|---:|---:|
| Ordinary compact vs ordinary compact | −0.978% | +0.254% | +0.158% |
| Both with ordinary three-way loop | −0.225% | +0.294% | −0.140% |
| Both with ordinary four-way loop | −0.225% | −0.040% | +0.531% |
| Both with three-way loop and short training suppressed on exceptions | −0.174% | −0.302% | −0.297% |
| Three-way loop with suppression vs ordinary three-way loop | −0.196% | +0.219% | +1.121% |
| Three-way loop with fallback vs ordinary three-way loop | −0.131% | +0.205% | +0.389% |

[Every policy](admission/results.csv) · [All original controls](admission/budget.csv) · [Independent arithmetic](admission/independent.csv) · [Application phases](transfer/rtl/phases.csv)

## Limitations and next step

- **Failed approaches.** The [suppression rule](admission/FALLBACK.md) can miss every exit indefinitely. The fallback fixes this case but loses to ordinary three-way prediction on the final eight. [Rewiring](parity/paired.csv) also helped raw. [Reference TAGE-SC-L](cbp/README.md) regressed under stock settings.
- **Timing.** P12 increases [predictor-slice cell area](physical/README.md) by 0.90% and nominal internal delay by 1.04%. Slow-corner setup and electrical failures remain. Docker disconnected before detailed routing finished. The [new service logic](admission/cost/README.md) has only local estimates.
- **Transfer.** [SoomRV](second/README.md) provides a second out-of-order implementation. Its memory system lacks the specific RSD learner. A [four-request policy](second/memory/README.md) on RSD reduced average cycles but had zero median change in each configuration.

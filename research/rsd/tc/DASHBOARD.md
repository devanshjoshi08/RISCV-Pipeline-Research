# Branch history research dashboard

**Hold the IEEE Transactions on Computers submission.** The state bound survived. A controlled RSD experiment shows why branch accuracy and execution time can move in opposite directions. The design lacks a reliable speed advantage over dedicated loop predictors. No manuscript has been started.

[Explore all 45 programs](results.html) · [Decision](DECISION.md) · [Experiment ledger](LOG.md) · [Novelty](PRIOR.md) · [Independent review](referee/README.md) · [Reproduction](README.md)

## What changed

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
- **Status.** All planned simulation batches are archived. The strongest open direction is to replicate the controlled memory interaction on another out-of-order core with a different memory learner and longer applications. The evidence supports a bounded mechanism and counterexample. A general performance claim remains open.

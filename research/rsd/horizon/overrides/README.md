# Fewer direction errors took more time

**Drop this allocation rule.** On the [CBP 2025 reference simulator](https://github.com/ramisheikh/cbp2025/tree/607496629452740887dc1b90a46834cc90dda1e0), the persistent policy made 237 fewer direction errors but the 12 runs took a total 6,587 more simulated cycles (+0.0824%). It reduced statistical corrector (SC) reversals by 210 of 21,237, only 0.99% against the [5% screening target](PLAN.md). None of the five interventions lowered pooled cycles. These related windows use 24M measured architectural instructions and 2,926,519 conditional predictions. Perfect indirect prediction, resolution-driven training and correct-path histories limit generalization.

The stock predictor recomputes votes at update. When the final recomputation is right, a random gate usually suppresses an otherwise possible TAGE allocation. We relaxed that rule when the issued and recomputed SC reversals both corrected the earlier TAGE-plus-loop answer. This can move useful decisions to the earlier computation. However, 10,891 of the 11,024 stock candidates already passed the extra check. It offered little discrimination. The [independent audit](AUDIT.md) found 827 fewer intermediate errors but a loss of 590 net fixes by SC. The [prior review](PRIOR.md) explains overlap with actual staged predictors.

| Policy at eligible correct recomputations | Native cycles | Final misses | Issued reversals | Estimated extra ticks vs stock at two ticks per reversal |
|---|---:|---:|---:|---:|
| Stock | 7,993,646 | 74,257 | 21,237 | 0 |
| Persistent | 8,000,233 | 74,020 | 21,027 | +6,167 |
| Always permit | 7,998,081 | 74,184 | 21,022 | +4,005 |
| Permit transient cases | 7,999,157 | 74,295 | 21,427 | +6,081 |
| Permit half | 8,001,004 | 74,344 | 20,965 | +7,086 |
| Suppress all | 7,996,909 | 74,230 | 21,281 | +3,351 |

A permission can still fail to obtain an entry. All policies retain the original allocation constraints and use the suppression draw. Further random draws diverge, so a single seed cannot establish small effects. No actual split-stage delay was added. The final column assumes an additive price for every individual reversal. [All runs](runs.csv) · [Zero to three ticks](summary.csv) · [Archived logs](logs.json.xz).

## Why the sign changes

The two web windows cost 8,922 additional cycles together. The other ten saved 2,335. The [post-hoc probe](WHY.md) reran the four pertinent cases, reproducing every original output byte, then matched mistakes by instruction sequence number and PC. The simulator's own wrong-path counter measures elapsed time from prediction to resumed fetch. It is one component of total time.

| Web window | Removed miss cost | New miss cost | Changed duration of misses in both | Total wrong-path change | Native cycle change |
|---|---:|---:|---:|---:|---:|
| First | −38,289 | +46,466 | +1,416 | +9,593 | +4,773 |
| Following | −42,991 | +40,330 | +6,211 | +3,550 | +4,149 |

The first removed 1,083 mistakes and introduced 989 more expensive ones. In the following window, the new mistakes cost less in total. The 5,356 retained mistakes collectively stalled fetch for longer. The [exact accounting](durations.csv) rules out a single constant penalty per error. It does not identify why instruction execution times changed. Any study of latency-weighted prediction needs to distinguish changes in *which* branches miss from changes in the duration of the *same* miss and to evaluate total time.

## Reproduction

Run `python3 -B check.py` and `python3 -B durations.py` here offline, plus [the cross-study checks](../reconcile.py). For a fresh run use the [guide](../README.md). The first instrumented test stopped at an empty-map assertion. CBP invokes termination before dispatching all outstanding resolution callbacks. The corrected instrument counts all predictions using the scoring observer, trains only at the actual callback and records outstanding entries. Stock had 150 pending across windows. No final outcomes feed the policy before execution. Keep assertions enabled in Python and C++.

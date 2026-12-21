# Testing the reference TAGE-SC-L corrector

[Protocol](PLAN.md) · [Epoch results](results.csv) · [P12 follow-up](results12.csv) · [Iteration sensitivity](results_causal.csv) · [Independent review](../review/README.md) · [Checks](../review/final.txt)

Use the actual predictor and execution callbacks from the [pinned CBP 2025 code](https://github.com/ramisheikh/cbp2025/tree/607496629452740887dc1b90a46834cc90dda1e0). Every test has six first and six later 2.4M-instruction windows. Exclude the first 400k instructions and include the zero-instruction drain. Both windows from a category are related. Counts below are aggregate changes in conditional errors and geometric means of paired cycle ratios. Positive means more. Table weights, loop predictor, local histories, path features and training schedule remain unchanged within each comparison.

| Encoding | Extra conditional errors | Cycle change | Windows faster / tied / slower |
|---|---:|---:|---:|
| P2 | +67 | +0.11174% | 3 / 0 / 9 |
| P2 marker | +31 | −0.03109% | 6 / 0 / 6 |
| 32 bits plus 8-bit count | +96 | +0.06961% | 3 / 0 / 9 |
| P12 | +59 | +0.06650% | 4 / 0 / 8 |
| P12 marker | +8 | +0.12491% | 2 / 0 / 10 |
| P12 with causal reset | +16 | −0.06383% | 8 / 0 / 4 |
| P12 marker with causal reset | +18 | +0.03742% | 5 / 0 / 7 |

## Limits

Only the 40-bit global feature of the statistical corrector changes. Inputs are the reference's backward-taken conditional bits. The shorter 24- and 10-bit taps are preserved. The longest key can distinguish all 128 ages for a fixed seed at fixed intermediate prediction, but many phases alias. This is not the path or history used by the main TAGE component. The logical feature and checkpoint width do not grow. No physical cost is inferred from host data structures or the printed size estimate. In the pinned header, `predictorsize` carries loop bits forward into the statistical corrector subtotal. We use within-implementation matching and make no absolute budget claim from that value. Stored `tc_raw` and instrumentation counters only check behavior and never participate in prediction. A real implementation would need additional update logic.

The reference driver supplies resolved direction to history updates at prediction time. It delays learning and assumes perfect indirect prediction. The dedicated loop table is active, but the iteration counter IMLI stays saturated on all measured conditional branches. The trace supplies a fall-through next PC when a branch is not taken. The stock reset requires a backward next PC on that exact event. [Independent trace decoding](../review/windows.csv) confirms this on every window. The follow-up [causal sensitivity](causal.py) uses the most recent observed taken orientation per PC. It uses additional unbounded state shared across all three causal arms. Its measured counter saturation is 2.56%. It cannot supply the target of a never-taken branch, and it is excluded from fixed-budget evidence. Its small cycle gain is accompanied by additional misses, and the early and late halves have different signs.

## Audit

The 60 stock-comparison, 24 P12 and 36 causal logs are archived in this directory. Modes −1 and 0 are unmodified stock and instrumented raw. They match in every epoch. Modes 1 and 2 are coded and marker only, 3 is the fixed counter. The P12 tables reuse unchanged stock and raw logs for the first two modes, so raw `full_repeats` in results12.csv counts **P2** matches. All diagnostic counters prefixed `full` include warm-up. A loop disagreement against TAGE is measured before final statistical correction. CPU cycle comparisons use only measured epochs. [Independent reconstruction](../review/cbp.py) checks counts and the effect of excluding drain. The P12 direction of the stock cycle contrast can reverse under one-window removal.

# Predicting a condition with only one available operand

The proposed signal was the rank of a ready input among the recent values of the missing input. With an order test, the median gives the same majority direction up to ties. Ranks can supply a confidence gate. Equality calls for repeated values. [Prior work and controls](../literature/one_operand.md).

Run in the research directory, with CBP_SRC pointing to the pinned competition source directory specified by collect.py and the [inputs](../inputs/README.md) prepared.

```
python3 -B rank/collect.py > rank/cbp00.csv
python3 -B rank/screen.py cbp00
python3 -B rank/collect.py --members 1 > rank/cbp10.csv
python3 -B rank/screen.py cbp10
```

The unit is an uncracked AArch64 macroinstruction, 0.8M warmup plus 1.6M measured per sample. The corrected reference in branches/refbp.h uses a 64-macro update delay with a drain on base misprediction. The screen identifies a current condition-code branch using the preceding flag producer when it has two distinct scalar register inputs with known last writes. There are no opcodes in the trace. This heuristic may include non-comparison instructions and omit flag chains or tests. Reset register provenance on detected discontinuities. For the main screen exactly one input must be still live with a writer at least 64 instructions back. This is **optimistic**. The current register mapping, membership of the pair and its eligibility need not be known at fetch. Distance does not imply execution.

For each PC, fit 20 order/equality predicates using the previous 64 feedback records after at least 16 examples, two of each outcome seen, and ≤1/32 errors in the ring. Model labels arrive with fixed delay, separately from the base. The run model assumes the usual correct-path direction history between occurrences, lagged training of the typical starting value and step of the missing input, and a current known input. Its control predicts both using typical initial values and steps. The BDP control hashes the previous trained operand difference with pending count, without the full published predictor. The stride control projects the missing operand's recent stride. Tables are unbounded. All models use lagged per-PC and side win-loss counters by TAGE confidence to choose an override on disagreement. No candidate changes the base update trace. The auxiliary BDP does use the oracle eligibility gate. Only the controls can be compared here. The PC 0x0 rows are full totals, individual PC rows omit low-count sites.

| Predictor | Member 0 net errors removed | Member 1 net errors removed |
|---|---:|---:|
| Constant learned bias | 35 | −4 |
| Exact known input | 74 | 15 |
| Quantized known input | 63 | 15 |
| Last missing input | −9 | 10 |
| Empirical majority (median) | 52 | 12 |
| Extreme rank only | 69 | 8 |
| Difference and pending count | 3,550 | 118 |
| Projected missing operand | 3,450 | 93 |
| Run counter with anchor | 1,857 | 136 |
| Run counter alone | 454 | 22 |

On the first samples 10,612 of 29,001 total baseline errors pass the eligibility gate. Of the 3,550 BDP-like savings, 1,670 come from a single compression PC ending 0814. The second set has 14,171 eligible errors but nearly all are from one floating-point sample that responds poorly. The stronger dynamic control is an existing loop idiom tracker. An independent callback test on four selected windows found 5,446/36,118 errors removed by a two-prior countdown vs TAGE and only 2/30,250 vs PIP. Different front-end timing and warmup preclude direct comparison with this table. See [audit](../audit/). Deprioritize this rank formulation and any naive extrapolation claim.

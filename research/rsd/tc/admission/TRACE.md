# Matched training on correct-path traces

Use [the second transfer suite](../transfer/README.md) without warming and the [57 x86 regions](../regions/README.md) with their first 500,000 instructions excluded. On x86 only, delay TAGE training by zero or sixteen instruction positions. The RV32 files use conditional ordinals and support immediate updates only. Apply the same rules in the [E28 harness](../../e28/study.cpp) with 4,096, 8,128 and 16,192 table bits. At every size the dedicated three-way loop learner is given immediate feedback and the underlying TAGE base is reduced to pay 512 bits. The RSD loop control additionally stores speculative counts and uses a different training schedule. There is no four-way arm in this serial model.

[All results](traces.csv) include each predictor's errors under the same policy and storage. [Contrasts](trace_effects.csv) first average per region inside each program. A negative error count or MPKI change favors the candidate. The 684 ordinary x86 settings matched the prior results exactly. These are sensitivity tests using exposed execution regions. No predictor here drives execution or predicts a target.

| P12 vs raw, 4,096 bits, immediate | 57 x86 regions, MPKI change | 8 RV32 programs, MPKI change | RV32 error change |
|---|---:|---:|---:|
| Loop, ordinary | −0.01974 | −0.00561 | −108 |
| Loop, direct allocation and suppression | −0.02794 | −0.00158 | −187 |
| Loop, fallback | −0.01979 | +0.00560 | −111 |

All 18 x86 loop comparisons against the same policy on raw improved mean MPKI across the three capacities, both delays and three policies. Each sign survives dropping any one of the 16 programs. On RV32 each of the three comparisons in the table changes sign with single-program omission. With fallback, unequal program lengths even give opposite signs for total misses and mean MPKI. With ordinary training and no loop table, gsm_dec accounts for 3,274 of the 3,321 saved errors. With the loop control it saves 283 while powerwindow adds 144 errors. The optimistic variant without a loop table is a poor summary of transfer.

Reproduction from the tc directory, after rebuilding the fourth RV32 batch and fetching the 57 x86 traces, uses

```sh
python3 -B admission/traces.py "$w/adm-traces" "$w/regions/branches" "$transfer"
cmp "$w/adm-traces/traces.csv" admission/traces.csv
python3 -B admission/score.py trace | cmp admission/trace_effects.csv -
```

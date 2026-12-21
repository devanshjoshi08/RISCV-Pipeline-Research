# SGF factorial-ablation analysis contract

This contract fixes the analysis before the four-cell experiment is run.  It
uses the existing 6-, 7-, and 8-stage benchmark harness and its ten canonical
workloads.  It does not authorize changes to the pipeline, predictor geometry,
counter behavior, initial state, BTB, RAS, or benchmark images.

## Treatment cells

The two binary factors are `S`, prediction-history freshness, and `T`,
prediction-time checkpointed PHT training.  A zero means disabled and a one
means enabled.

| Variant | `S` speculative history at prediction | `T` checkpointed PHT training | Required identity |
| --- | ---: | ---: | --- |
| A | 0 | 0 | The current canonical `baseline` exactly |
| B | 0 | 1 | Resolved/non-speculative prediction history; train with the prediction-time checkpoint |
| C | 1 | 0 | Current SGF speculative-update/recovery behavior; train with live resolution-time history |
| D | 1 | 1 | The current canonical `sgf` exactly, with `CONF_FILTER=0` |

The labels `B` and `C` are experimental variant labels only.  They must not be
called SGF in the CSV or report.  In particular, `D` alone may be described as
current SGF.

For every dynamic conditional branch, the checkpoint used by `T=1` is the
pre-prediction GHR state which formed that branch's PHT index.  `T=0` uses the
live GHR present at resolution.  This distinction is made independently of
whether the prediction itself used resolved (`S=0`) or speculative (`S=1`)
history.  The `S=1` recovery and all non-direction prediction mechanisms must
remain the current SGF behavior.

## Primary CSV: one measured row per cell

`results_new/sgf_factorial_ablation.csv` is the source-of-truth measurement
file.  It has exactly 120 rows: 10 workloads × 3 stages × 4 variants.  It is
long-form rather than a precomputed wide comparison table so that every
reported comparison can be reproduced from the four measured cells.

The header, field order, types, and rendering are fixed as follows:

```text
benchmark,stage,variant,speculative_history,checkpoint_training,backend,cycles,retired_instructions,conditional_branches,mispredictions,cpi,mpki,mispredict_rate_pct,checksum,matched_retired_instructions,matched_conditional_branches,matched_checksum,canonical_reproduction
```

| Field | Type / required values | Meaning |
| --- | --- | --- |
| `benchmark` | canonical workload name | One of the ten images selected by the existing evaluation runner. |
| `stage` | integer: `6`, `7`, `8` | Pipeline depth. |
| `variant` | `A`, `B`, `C`, `D` | Treatment cell defined above. |
| `speculative_history` | `0` or `1` | `S` factor. |
| `checkpoint_training` | `0` or `1` | `T` factor. |
| `backend` | `icarus` for primary rows | Simulator producing the row.  The primary matrix is Icarus. |
| `cycles` | positive integer | Program-reported elapsed cycles. |
| `retired_instructions` | positive integer | Program-reported retired instructions. |
| `conditional_branches` | positive integer | Program-reported conditional branch counter (the existing runner's `branches` field, renamed for this study). |
| `mispredictions` | non-negative integer | Program-reported conditional direction mispredictions. |
| `cpi` | decimal, six places | `cycles / retired_instructions`. |
| `mpki` | decimal, six places | `1000 * mispredictions / retired_instructions`. |
| `mispredict_rate_pct` | decimal, six places | `100 * mispredictions / conditional_branches`. |
| `checksum` | `0x` plus eight lowercase hex digits | Program result word. |
| `matched_retired_instructions` | `yes` or `no` | Equality with A/B/C/D peers at the same workload and stage. |
| `matched_conditional_branches` | `yes` or `no` | Equality with those peers. |
| `matched_checksum` | `yes` or `no` | Equality with those peers. |
| `canonical_reproduction` | `yes`, `no`, or `n/a` | A is `yes` only if its full measured tuple matches `results_new/results.csv` baseline; D is `yes` only if it matches its canonical SGF tuple.  B/C are `n/a`. |

The old runner calls its instruction counter `instructions` and branch counter
`branches`; the factorial file uses explicit names while preserving their exact
values.  Computed decimal values are derived from the integer columns, not
treated as independently measured values.  The data writer must reject a
missing cell, a duplicate `(benchmark, stage, variant)` key, a factor/label
mismatch, or any `no` in the three matched-architecture columns.  It must also
reject `canonical_reproduction=no` for A or D.

If a Verilator cross-check is run, record its raw rows in
`results_new/sgf_factorial_artifacts/simulator_crosscheck.csv` with the same
columns plus leading `simulator`; do not mix them into the primary 120-row CSV.
For every selected cross-check cell, exact equality is required for cycles,
retired instructions, conditional branches, mispredictions, and checksum.

## Per-workload comparisons

For a fixed workload and stage, let `X` denote a positive metric value in cell
X (for example, `A_cycles`).  Each ordered comparison `L -> R` uses these
definitions:

| Quantity | Formula | Interpretation |
| --- | --- | --- |
| Speedup | `cycles_L / cycles_R` | Greater than one is faster on R. |
| Speedup percent | `100 * (cycles_L / cycles_R - 1)` | Positive is faster on R. |
| CPI reduction percent | `100 * (cpi_L - cpi_R) / cpi_L` | Positive is lower CPI on R. |
| Misprediction reduction percent | `100 * (mispredictions_L - mispredictions_R) / mispredictions_L` | Positive is fewer misses on R.  If both counts are zero, render `0.000000`; if only L is zero, render `n/a`. |
| MPKI reduction percent | `100 * (mpki_L - mpki_R) / mpki_L` | Same zero convention as mispredictions. |
| Mispredict-rate change | `mispredict_rate_pct_R - mispredict_rate_pct_L` percentage points | Negative is better. |

The report must give a per-workload, per-stage row for each of these five
pre-registered comparisons, with cycles, CPI, conditional branches,
mispredictions, MPKI, speedup, and the stated reductions:

| Comparison | Causal interpretation under the matched cell definitions |
| --- | --- |
| `A -> B` | Prediction-time checkpointed training alone with resolved-history prediction. |
| `B -> D` | Speculative-history freshness with checkpointed training held fixed. |
| `A -> C` | Speculative-history prediction with legacy live training held fixed. |
| `C -> D` | Prediction-time checkpointed training with speculative history held fixed. |
| `A -> D` | The existing combined current-SGF result. |

The report should label a negative speedup as a regression and report the
actual signed value.  It must not infer a cycle effect directly from a miss
count: the two are reported separately.

## Suite aggregation

For one stage and an ordered comparison `L -> R`, the full-suite speedup is the
geometric mean over the ten workload speedup ratios:

```text
G(L -> R) = exp((1/10) * sum_i ln(cycles_i,L / cycles_i,R))
suite speedup percent = 100 * (G(L -> R) - 1)
```

This is the same equal-workload geomean convention already used by
`results_new/analysis_summary.md`.  Never compute suite speedup from summed
cycles because benchmark runtimes differ substantially.  The report must give
`G` and its signed percentage for all five comparisons at stages 6, 7, and 8,
and state the workload count (`n=10`).  It may additionally show arithmetic
means of workload-level MPKI/misprediction reductions, clearly labeled as
descriptive rather than a performance aggregate.

## Factorial effects on a multiplicative performance scale

Cycles are positive and speedup composes multiplicatively, so the factorial
analysis is performed on `y = ln(cycles)`.  This makes an effect invariant to
which cell is written as numerator and aligns it exactly with suite geomeans.
For one workload/stage define the two conditional log-speedup effects:

```text
s_live       = ln(A_cycles / C_cycles)
s_checkpoint = ln(B_cycles / D_cycles)
t_resolved   = ln(A_cycles / B_cycles)
t_spec       = ln(C_cycles / D_cycles)
```

The primary per-workload/stage factorial estimates are:

```text
speculative-history main effect = (s_live + s_checkpoint) / 2
checkpointed-training main effect = (t_resolved + t_spec) / 2
interaction = s_checkpoint - s_live = t_spec - t_resolved
            = ln((B_cycles * C_cycles) / (A_cycles * D_cycles))
```

All three estimates are reported both as log-speedup and as an equivalent
percent, `100 * (exp(effect) - 1)`.  A positive main effect means the factor
lowers cycles on average across the other factor's two levels.  A positive
interaction means the speculative-history effect is larger when checkpointed
training is present, equivalently that checkpointed-training is larger when
speculative history is present.  A negative interaction means the mechanisms
partly substitute for each other.  Zero means their effects are additive on
the log-cycle scale.

For a stage-wide factorial estimate, average the corresponding log effects
over the ten workloads, then exponentiate once.  Equivalently, the stage-wide
speculative main-effect ratio is:

```text
exp(E_S) = sqrt(G(A -> C) * G(B -> D))
exp(E_T) = sqrt(G(A -> B) * G(C -> D))
exp(E_I) = G(B -> D) / G(A -> C) = G(C -> D) / G(A -> B)
```

These identities are mandatory cross-checks on the rounded report tables.
They permit a precise answer to the mechanism question without pretending that
the two main-effect percentages are additive shares.  The combined result
obeys, on this scale:

```text
ln G(A -> D) = E_S + E_T
```

The interaction cancels on the A-to-D diagonal because each balanced main
effect already averages the two levels of the other factor.  It is still a
mechanistically important result: it says how the allocation changes between
the two valid paths, `A -> B -> D` and `A -> C -> D`.  The report must show it
separately; multiplying rounded percent changes or describing the two
main-effect percentages as shares of `A -> D` is invalid.

## Required report structure

`results_new/sgf_factorial_ablation_report.md` must contain, for every stage:

1. A four-cell configuration table and a canonical-reproduction table proving
   A and D match their existing canonical rows.
2. A full per-workload table of raw A/B/C/D metrics or four clearly linked
   per-cell tables, followed by five per-workload comparison tables defined
   above.
3. A ten-workload geomean table for `A -> B`, `B -> D`, `A -> C`, `C -> D`,
   and `A -> D`.
4. A factorial table containing both main effects and interaction in log and
   equivalent-percent form, plus the algebraic identity check.
5. Direct answers, with the measured signed values, to: how much of the
   original gain is associated with speculative history; how much is
   associated with checkpointed PHT training; whether speculative history is
   beneficial when training is fixed (`B -> D`); and whether the combined
   result is primarily a main mechanism or a material interaction.

The wording must distinguish the two conditional estimates whenever the
interaction is nonzero.  `B -> D` is the cleanest answer to whether speculative
history remains beneficial with training held constant, and `C -> D` is the
matching answer for checkpointed training.  The averaged factorial main effect
is the balanced summary across both training/history levels.

## Validation gates

The Icarus primary matrix must complete all 120 rows and pass architecture
equality within each workload/stage four-cell set: retired instructions,
conditional branches, and checksum must be identical.  The A and D rows must
also reproduce their archived canonical results exactly, including cycles and
mispredictions.  Any failure is a failed experiment, not a performance result.

Run the practical Icarus/Verilator cross-check on the same four representative
workloads already used by the current validation report
(`bench_branch_heavy`, `coremark`, `huffbench`, `crc32`), across stages and all
four variants: 48 paired backend configurations.  If runtime permits, extend
the cross-check to the full matrix.  The report must state the exact scope and
whether all five reported fields matched.

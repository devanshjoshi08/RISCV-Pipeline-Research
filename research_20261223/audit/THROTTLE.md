# Omitted allocation draws

## What is being changed

Some public TAGE designs first compute whether a tagged allocation is eligible and then apply a probabilistic throttle when the final prediction is correct. At the point of the throttle, setting an already-false eligibility flag to false has no immediate effect on allocation. Evaluating the condition still advances a stateful generator. Two different equivalence claims must therefore be distinguished.

* The branch currently training the predictor takes the same allocation path if the check is skipped with the flag already false. This requires checking the flag after all prior allocation filters and retaining other updates, including alternate-provider training.
* Future replacement decisions can differ because the generator no longer advanced. With a shared generator these changes can also reach loop or register predictors. Skipping the call is an algorithm variation. A compiler cannot generally remove its side effect.

For example, the all-skip policy has the following local logic, after the pre-existing training and flag calculations.

```cpp
if (pred_taken == resolveDir && ALLOC && ((MYRANDOM() & 31) != 0))
    ALLOC = false;
```

The submitted implementations omit the `ALLOC &&` guard in this expression. If eligibility is still true, the random draw must still take place. In PIP, the prediction being tested here is the direction recomputed at training, which can differ from the direction issued by the full predictor. This is distinct from the first visible user-level branch after warmup.

## Controls

The [protocol](DEAD_PROTOCOL.md) predates these runs and reuses the [fixed panel](PANEL.md). The predictor control must pass an exact SHA-256 comparison against the untouched 24-byte conditional stream from that panel and reproduce its errors and timing. All versions process the same first 400,000 architectural fetches. The first eligible update for each predictor occurs in execute order after this threshold. It can belong to a branch fetched during warmup. The first-skipped and all-skipped trials check the same event, source PC, completion cycle, current fetch cursor and earlier draw count within each predictor. Neither introduces a latency change. Every architectural branch PC and outcome is matched. A direction change after the first omitted draw can alter the subsequent simulation trajectory.

The `draws` column counts requests from the warmup boundary through the last simulated callback, including speculative loop draws where applicable. The simulator ends without draining all in-flight operations. The `gates` counter counts calls that pass the correct-direction condition before short-circuiting. The `eligible` counter counts gates with a false allocation flag. The `skips` column counts calls actually omitted. The number of requests in two runs can differ by more or less than the number deliberately skipped due to downstream feedback. All delay figures count architectural instructions from the current fetch cursor, and all cycle totals use the measurement definition in `PANEL.md`.

## Hardware interpretation

The experiment counts software generator requests. The model does not charge time or energy to execute them. Reducing request traffic might ease arbitration for an on-demand hardware generator or make clock gating possible. A free-running generator, a design broadcasting one sampled word to several updates, or a per-fetch random vector may see a different effect. Preserving every future random choice in a stateful design still requires an equivalent state transition. Logic depth, throughput, energy and silicon costs have not been measured. The cycle differences here arise from changed predictor and scheduler state. They cannot support an energy or speed claim for the guard.

## Reproduction

```sh
shasum -a 256 -c dead_protocol.sha256
python3 -B throttle_sources.py > check_sources.csv
python3 -B gate_rates.py > check_rates.csv
python3 -B draw_panel.py > check_dead_pairs.csv
python3 -B dead_score.py check_dead_pairs.csv > check_dead_results.csv
cmp dead_pairs.csv check_dead_pairs.csv
cmp dead_results.csv check_dead_results.csv
```

The earlier `dead_draws.*` files contain only a failed compile attempt with a missing standard header. The data are in `dead_pairs.csv`. No old simulation output was used in place of a failed run.

## Version boundary

`throttle_sources.csv` checks the normalized conditional in ten preprocessed translation units with the public archive checksums from `cbp_archives.csv`. A positive result establishes that the expression is compiled into the tested source, without assuming execution frequency. Gate lines below are in the original source. The pinned upstream revision is [6074966](https://github.com/ramisheikh/cbp2025/tree/607496629452740887dc1b90a46834cc90dda1e0).

| Source | Gate | Scope |
| --- | ---: | --- |
| 192 KiB reference | 1401 | `cbp2016_tage_sc_l_192kb.h` |
| BALL, submission 56 | 1400 | Inherited standard-size header |
| PIP, submission 19 | 1417 | Submitted TAGE header |
| RUNLTS, submission 44 | 1536 | `my_cond_branch_predictor.cc` |
| MPP, submission 53 | 1428 | Submitted TAGE header |
| LVCP, submission 15 | 1127 | Submitted TAGE header |
| CSC, submission 27 | 1235 | Only when base training runs |
| Bullseye, submission 36 | Inactive | Condition commented out |
| Ros, submission 2 | Inactive | `OPT_TAGE_ALLOC` selects another path |
| Seznec, submission 37 | Different | Other filters use `ALLOC &=` with different masks |

The [Ros workshop paper](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/cbp2025-final2-Ros.pdf) already describes removing random choices in allocation. That design changes the policy. The specific experiment here holds the current eligible allocation decision intact and isolates the downstream effect of advancing random state when eligibility was already false.

## Results

All 12 native controls matched the untouched panel. The correct-prediction gate is already ineligible on 1,477,088 of 1,482,373 PIP gates and 1,477,273 of 1,484,003 RUNLTS gates. Relative to all native generator calls, these shares are 94.38% and 94.25%. Totals below are pooled across the six measured windows.

| Predictor | Omission policy | Generator requests | Changed directions | Errors | Cycles |
| --- | --- | ---: | ---: | ---: | ---: |
| PIP | None | 1,565,081 | 0 | 28,276 | 4,281,248 |
| PIP | One per window | 1,574,844 | 3,379 | 28,187 | 4,274,700 |
| PIP | All eligible | 85,589 | 3,420 | 28,246 | 4,283,877 |
| RUNLTS | None | 1,567,376 | 0 | 29,166 | 4,272,962 |
| RUNLTS | One per window | 1,567,765 | 4,106 | 29,260 | 4,274,286 |
| RUNLTS | All eligible | 89,986 | 4,232 | 29,118 | 4,268,982 |

Omitting one draw per window led to nearly as many changed predictions as omitting all eligible draws, measured against the same native reference. These counts do not establish that the same predictions changed. For PIP on compression, the first changed direction after a single omission was 889,918 instructions later. The single omission can increase total request traffic because the changed directions and update order alter which other predictor paths run.

PIP's pooled error advantage was 890, 1,073 and 872 for native, one omission, and all omissions. RUNLTS's cycle advantage was 8,286, 414 and 14,895. Neither the pooled nor the per-window winner changed for either metric in this follow-up. The large number of directions changed does not establish bias in the expected performance, or the distribution of possible rank shifts.

The older PIP samples used for `gate_rates.csv` are a separate control. Native pass fractions were 17,178/549,385 on web and 9,224/299,223 on int. Only 17 and 63 respective passes reached the allocation-depth decision. A pass can reveal that the gate was already ineffective, but a rejection cannot. The callback experiment therefore measures eligibility directly before the draw. No distributional equivalence to an alternative generator is inferred.

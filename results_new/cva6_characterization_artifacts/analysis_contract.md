# CVA6 characterization analysis contract

This contract was fixed before inspecting characterization results. It does
not change predictor parameters, predictor decisions, pipeline behavior, or
the workload set.

## Comparison views

The primary view is the **C-host run** with independent matched B and C
reference predictors driven by the same accepted-prediction and eligible
resolution events. C controls the actual frontend in this view. The B-host
version of the same comparison is a required sensitivity check because the
host predictor changes fetched wrong-path work and event timing.

A separate **same-active-C-PHT shadow** reads the active C-trained table with
resolved history. It neither trains an independent table nor affects the DUT.
This reproduces the comparison used by the existing custom-core
characterization and is the only direct cross-core shadow comparison. It must
not be labeled as the independently trained CVA6 B predictor.

All resolved conditional branches in the marker-delimited benchmark region are
included. `update_eligible` distinguishes branches permitted to train at
resolution from a same-cycle killed resolve. Results also expose retired and
later-killed subsets. Accepted predictions killed before resolution are
outside the requested resolved-branch population.

## Raw event schema

Each B-host and C-host event file has one row per resolved conditional branch.
Rows are emitted only after the branch retires or an older flush proves that it
was killed.

| Field | Definition |
|---|---|
| `workload`, `host_variant`, `event_id` | Workload, actual controlling host (`B` or `C`), and monotonic run-local event identity. |
| `sgf_sequence`, `pc` | Carried dynamic checkpoint identity and branch PC. |
| `predict_cycle`, `resolve_cycle`, `age` | Accepted-prediction cycle, eligible-resolution cycle, and their exact difference. |
| `unresolved_older` | Older accepted conditional branches not yet resolved immediately before this prediction; earlier slots accepted in the same fetch packet count as older for a later slot. |
| `b_ghr`, `c_ghr`, `resolved_ghr`, `speculative_ghr`, `history_diff` | Prediction histories and an equality flag sampled before prediction-edge updates. |
| `b_index`, `c_index`, `b_counter`, `c_counter` | PHT indices and two-bit counter values used for the independent B/C lookups. Counters are encoded as decimal 0 through 3. |
| `b_pred`, `c_pred`, `actual_taken` | Both prediction directions and resolved direction. |
| `b_correct`, `c_correct`, `disagree`, `winner` | Derived correctness and unique winner (`B`, `C`, or `agree`). |
| `host_mispredict`, `direction_mispredict`, `target_mispredict` | Actual host redirect and mutually exclusive direction/target classification. Any residual host miss is reported as `other`. |
| `predicted_target`, `actual_target` | Target evidence used for classification. CVA6 conditional branches are expected to have zero target-only misses because their execute logic defines conditional misprediction by direction. |
| `eventually_killed`, `retirement_ordinal` | Whether an older event kills the resolved branch before retirement; surviving branches receive an architectural retirement ordinal. |
| `same_pht_b_pred`, `same_pht_b_correct`, `same_pht_b_counter` | C-host-only resolved-history lookup into the active C PHT for comparison with the custom monitor. |

Raw event logs remain in the isolated CVA6 checkout because roughly 7.7
million B/C events make an uncompressed repository CSV unnecessarily large.
The requested result CSVs contain lossless aggregates for every requested
stratum.

## Fixed bins and denominators

Unresolved depth uses exact bins `0`, `1`, `2`, `3`, `4`, `5`, and `6+`.
Six is the frozen GHR length, so outcomes older than that cannot appear
explicitly in the index. Prediction age uses `0-3`, `4-7`, `8-15`, `16-31`,
`32-63`, and `64+` cycles. These power-of-two ranges cover the short path and
unbounded queue/scoreboard stalls and were chosen before results.

- Disagreement percentage is `100 * disagreements / resolved predictions`.
- B and C accuracy are `100 * correct / resolved predictions`.
- B and C win rates are `100 * wins / disagreements`. A zero-disagreement bin
  has a blank win rate, not zero percent.
- `MPKI = 1000 * mispredictions / retired instructions`.
- `CPI = cycles / retired instructions`.
- Workload SGF speedup is `B cycles / C cycles`; suite speedup is the equally
  weighted geometric mean of the ten workload ratios.

The detailed CSV is long-form. Its keys are `scope`, `workload`,
`host_variant`, `predictor_comparison`, `population`, `dimension`, and `bin`.
Dimensions include overall, unresolved depth, prediction age, each PHT counter,
the counter pair, history equality, and host miss class. Every row reports
prediction/disagreement/correct/win counts and rates, history-difference and
kill counts, direction/target/other misses, mean age, and mean unresolved
depth. `scope=suite_pooled` sums event counts across all ten workloads.

The summary CSV has one primary C-host row per workload and one pooled suite
row. It adds actual B/C cycles and misses, speedup, architectural counts and
signature, same-PHT shadow metrics, and the existing custom six-stage
same-PHT-shadow metrics. The suite row reports the ten-workload geomean
speedup.

## Relationship and cross-core analysis

Across exactly the ten fixed workloads, report Pearson `r` and Spearman `rho`
for:

1. actual B/C speedup versus primary C-host independent-predictor disagreement
   percentage; and
2. actual B/C speedup versus C's win share among disagreements.

No workload is removed, no threshold is fitted, and no p-value or causal claim
is attached to these ten-point descriptive correlations. A scatter/table must
show all workloads so outliers and sign reversals remain visible.

The existing custom-core comparison covers all ten workloads and stages 6, 7,
and 8. It uses an SGF-host same-PHT resolved-history shadow, whole-program
counts, and no dynamic prediction-age field. Cross-core comparisons therefore
use CVA6's same-active-PHT view for disagreement/winner/depth quantities and
show every custom stage rather than selecting the most favorable one. Dynamic
age is reported for CVA6 only; pipeline stage count is not substituted for a
missing custom-core age measurement. Binary/runtime and measurement-window
differences are stated as limits.

## Required checks

The aggregator rejects results unless:

- event age equals `resolve_cycle - predict_cycle` and is nonnegative;
- event IDs are unique within each workload/host run;
- B/C correctness and disagreement equal the recorded predictions and actual
  outcome, with exactly one winner on every binary disagreement;
- history equality agrees with the recorded histories;
- PHT counters are in `[0,3]`;
- direction and target-only miss classes are mutually exclusive and the host
  direction class agrees with the controlling prediction;
- killed events have no retirement ordinal;
- update-eligible event counts equal the exact predictor-update branch counter
  for every workload and host;
- all ten B/C performance pairs retain identical retired instructions,
  conditional branches, architectural signatures, and prior architectural
  equivalence status; and
- both host views are present for every workload.

The executable aggregator is
`verif/sgf_feasibility/characterization_analyze.py` in the isolated CVA6
checkout.

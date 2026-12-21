# Why SGF is neutral on CVA6

## Result

The CVA6 result is **not explained by an absence of stale-history opportunities or by a short prediction-to-resolution interval**. On the C execution stream, the speculative and resolved lookup histories differ for **30.592%** of the 3,856,230 measured conditional branches. Prediction-to-resolution age averages **8.124 cycles**, ranges from 3 to 23 cycles, and 43.140% of branches are predicted with at least one older unresolved conditional branch.

When both directions are read from the **same active C-trained PHT**, speculative history disagrees with a resolved-history shadow on **14.986%** of branches and C is correct on **75.831%** of those disagreements. That corresponds to a 7.742 percentage-point direction-accuracy advantage for the speculative lookup on that fixed table.

The advantage disappears when B and C maintain their own matched PHT state. On the same C-host dynamic event stream, the independently trained predictors disagree on **9.301%** of branches, but C wins only **48.578%** of disagreements. B-reference accuracy is 85.542%; C accuracy is 85.278%. In the actual standalone runs, B has 546,031 misses and C has 567,724, while the ten-workload geomean speedup is **0.998730x (-0.127%)**.

The evidence therefore points to **PHT-state and training-index feedback cancelling the immediate benefit of fresher history in CVA6**. The same-table shadow shows that fresher history often selects a better counter in the C-trained table. Once each predictor builds a table under its own index stream, beneficial and harmful interference nearly balance. This is a characterization result for the fixed 64-entry predictor; no parameter tuning or redesign was performed.

## Measurement contract

The experiment retains the validated resolution-trained CVA6 B/C implementation and its fixed geometry:

- 64 two-bit counters initialized to `01`;
- six history bits;
- `PC[6:1] XOR GHR` indexing;
- identical prediction acceptance, resolution eligibility, clearing, BTB, RAS, and checkpoint-indexed training rules;
- B uses resolved history for prediction; C uses speculative history and resolved history for recovery.

All added logic is simulation-only and passive. It observes accepted conditional predictions, exact sequence-tagged metadata through the instruction queue and scoreboard, eligible resolution, and retirement or a later older flush. It cannot drive fetch, recovery, the predictor, or architectural state.

Two comparisons are kept separate:

1. **Independent B versus C:** matched reference predictors train independently while consuming the same host stream. The C-host run is the primary view; the B-host run is a sensitivity check.
2. **Same active C PHT:** the active C-trained PHT is read with speculative and resolved histories without changing it. This matches the existing custom-core observer, but it is not the standalone B predictor.

The bins were fixed before inspecting results. Unresolved depth is reported as 0, 1, 2, 3, 4, 5, and 6+; observed depth ranges from 0 to 4. Dynamic age bins are 0–3, 4–7, 8–15, 16–31, 32–63, and 64+ cycles; observed age ranges from 3 to 23 cycles.

## Architectural correctness and observer checks

All ten B/C pairs have byte-identical ordered RVFI traces from reset through the terminal signature. Retired instruction counts, conditional-branch counts, and signatures match for every workload. The instrumentation reproduces the prior uninstrumented cycle and miss counts exactly.

The analysis validates every event's sequence/PC ownership, `resolve_cycle - predict_cycle` age, unresolved count, gshare index, two-bit counter range, direction correctness, winner category, miss class, update eligibility, and retirement status. It reconciles each host's event count with the performance counter. Across both host modes, 7,712,460 resolved conditional records pass these checks.

No measured branch was killed after resolution, and no ineligible conditional resolve occurred inside the benchmark regions. These bare-metal workloads deliberately contain no exception or host flush in their marker-delimited regions. The observer still tracks and asserts the retirement/kill lifecycle; the zero count is a property of this workload run, not an assumption in the instrumentation.

All 567,724 C-host conditional misses are direction misses. Target-only and residual miss counts are zero. This agrees with CVA6's direct conditional target generation and separates the reported SGF effect from BTB/target behavior.

## Per-workload comparison

The disagreement and winner columns below use the primary C-host independently trained B/C comparison. The same-PHT columns show the non-mutating resolved-history shadow on the C-trained table.

| Workload | Actual C/B speedup | Independent disagree | C wins on disagreements | Same-PHT disagree | Same-PHT C wins |
|---|---:|---:|---:|---:|---:|
| branch-heavy | 1.019043x | 11.028% | 59.910% | 19.424% | 63.171% |
| CoreMark | 1.007282x | 14.914% | 56.572% | 25.599% | 80.544% |
| huffbench | 0.983604x | 10.802% | 45.809% | 28.273% | 84.657% |
| crc32 | 1.000001x | 0.001% | 100.000% | 0.097% | 99.408% |
| aha-mont64 | 0.993560x | 13.110% | 48.305% | 14.439% | 55.376% |
| edn | 1.000002x | 0.001% | 80.000% | 0.001% | 100.000% |
| matmult-int | 1.000003x | 0.002% | 70.000% | 0.001% | 50.000% |
| nettle-aes | 0.998028x | 4.640% | 19.086% | 8.935% | 49.391% |
| sglib-combined | 1.000413x | 19.039% | 49.607% | 21.706% | 69.787% |
| statemate | 0.985819x | 5.310% | 16.698% | 8.847% | 70.002% |
| **Pooled/geomean** | **0.998730x** | **9.301%** | **48.578%** | **14.986%** | **75.831%** |

The table explains why an opportunity count alone does not predict performance. huffbench has a very favorable same-PHT shadow but loses after the tables train independently. sglib-combined has the highest independent disagreement rate but is nearly neutral. statemate and nettle-aes have low C winner shares under independent training and regress. CoreMark and branch-heavy retain C winner shares above 50% and improve.

Across the fixed ten workloads, independent disagreement frequency has Pearson `r = 0.124` and Spearman `rho = 0.273` with actual speedup. C's win share on disagreements has Pearson `r = 0.392` and Spearman `rho = 0.564`. These are descriptive ten-point relationships, without a fitted threshold, p-value, workload removal, or causal interpretation. Same-PHT disagreement frequency is essentially unrelated to actual speedup (`r = 0.022`, `rho = 0.042`), reinforcing that the shadow is an opportunity measure rather than a standalone performance prediction.

## Unresolved branches and dynamic age

| Older unresolved conditionals | Share of predictions | Independent disagree | Independent C wins | B accuracy | C accuracy | Same-PHT disagree | Same-PHT C wins |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 56.860% | 6.224% | 48.332% | 86.128% | 85.921% | 1.216% | 55.569% |
| 1 | 33.022% | 12.668% | 45.651% | 85.486% | 84.384% | 31.306% | 74.949% |
| 2 | 7.041% | 17.489% | 55.827% | 80.773% | 82.811% | 27.864% | 71.930% |
| 3 | 2.874% | 10.342% | 62.275% | 87.935% | 90.474% | 66.551% | 92.599% |
| 4 | 0.204% | 24.627% | 50.905% | 62.199% | 62.645% | 40.617% | 60.194% |

The history registers differ on only 3.159% of depth-zero predictions, but on 63–99% at depths one through four. The same-PHT comparison responds as expected: disagreement rises sharply when older branches are unresolved and C wins most of those cases. Independent training changes the result, especially at depth one, where B wins 54.349% of disagreements. This is direct evidence that accumulated PHT state, rather than the availability of speculative history, controls the final balance.

| Prediction-to-resolution age | Share of predictions | Independent disagree | Independent C wins | B accuracy | C accuracy | Same-PHT disagree | Same-PHT C wins |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0–3 cycles | 14.336% | 7.191% | 45.390% | 90.206% | 89.543% | 5.547% | 55.109% |
| 4–7 cycles | 26.687% | 15.166% | 47.847% | 75.285% | 74.632% | 13.752% | 67.087% |
| 8–15 cycles | 56.090% | 7.239% | 49.535% | 88.817% | 88.750% | 16.250% | 78.173% |
| 16–31 cycles | 2.888% | 5.617% | 63.118% | 93.574% | 95.048% | 48.710% | 95.181% |

Longer dynamic age does not make C systematically worse. C's winner share increases with age in both views and reaches 63.118% in the independent comparison and 95.181% in the same-PHT shadow for 16–31 cycles. The full-suite neutrality therefore cannot be attributed to CVA6 simply resolving branches too quickly or having too few unresolved branches.

## History and PHT-state evidence

In the primary C-host stream, B and C lookup histories differ on 1,179,683 branches (30.592%). When the histories differ, the same-PHT directions disagree 48.988% of the time and C wins 75.831% of those disagreements. When histories are equal, the same-PHT directions never disagree, as required.

The independently trained tables can disagree even when the histories are equal: their disagreement rate is 4.618% in that subset. This can only arise from accumulated PHT-state divergence, because the PC and lookup history are then the same. When histories differ, independent disagreement rises to 19.927%, but C wins only 47.796% of those cases.

Counter-pair aggregates in `cva6_characterization.csv` expose the state behind each prediction. Of independent B/C disagreements, 71.143% involve at least one weak counter (`01` or `10`) and 28.857% are strong opposite pairs (`00/11` or `11/00`). In the same-PHT shadow, 48.294% of disagreements select strong opposite counters at two different indices. These measurements show substantial index-dependent aliasing and learned-state differences; they do not identify a particular branch pair as the cause.

The B-host sensitivity run leads to the same conclusion. It observes a 9.767% independent disagreement rate, but C wins only 45.302% of disagreements and trails B by 0.918 percentage points of accuracy. The primary C-host result is less unfavorable to C, yet still nearly balanced. The conclusion is not an artifact of choosing only the C trajectory.

## Comparison with the custom pipeline

The direct observer-to-observer comparison is the same-active-PHT view:

| Core/view | GHR differs | Same-PHT disagreement | C wins on disagreements | Net C direction-accuracy advantage | Standalone C/B geomean |
|---|---:|---:|---:|---:|---:|
| CVA6 C host | 30.592% | 14.986% | 75.831% | +7.742 points | 0.998730x |
| Custom stage 6 | 25.589% | 9.486% | 80.405% | +5.768 points | 1.017565x |
| Custom stage 7 | 25.151% | 8.161% | 77.994% | +4.569 points | 1.016822x |
| Custom stage 8 | 25.073% | 11.494% | 81.453% | +7.230 points | 1.015334x |

CVA6 has more history divergence, more same-PHT disagreement, and a same-table net accuracy advantage comparable to or larger than the custom core. Yet its standalone C does not improve. This rules out the simple explanation that SGF is neutral because CVA6 lacks sufficiently stale global history.

The standalone custom B/C result is not a pure history-freshness ablation. The custom baseline trains its PHT at the **live resolution-time GHR**, while custom SGF trains at the carried prediction-time checkpoint. CVA6 B and C both train at their respective prediction-time checkpoints. The custom 1.5–1.8% gain therefore combines speculative-history freshness with correction of the baseline's training index. No existing custom run independently separates those effects.

Other differences limit stronger attribution: the custom predictor is BTB-hit gated, includes direct JAL in its history/update stream, uses `PC[7:2]`, and may repeat speculative shifts while fetch is held; CVA6 predecodes conditionals, excludes JAL from the matched gshare update stream, and uses compressed-aware `PC[6:1]`. The custom observer also covers whole-program execution, while CVA6 characterization uses the benchmark markers. Custom dynamic prediction age and eventual post-resolution kill status were not previously recorded, so this report does not infer them from nominal pipeline stages.

## Evidence-supported hypotheses

1. **Strongly supported: table-state feedback cancels CVA6's immediate freshness benefit.** The C-trained same-PHT shadow favors C by 7.742 accuracy points, but independently trained C trails B by 0.265 points on the identical C-host branch stream. Equal-history disagreements and strong opposite counter pairs directly demonstrate accumulated table divergence.
2. **Supported confounder: the custom speedup includes a training-index correction absent from the CVA6 comparison.** Custom B trains with live resolution history; custom C and both CVA6 modes train with prediction checkpoints. The existing custom 1.5–1.8% number cannot be assigned entirely to speculative history.
3. **Supported rejection of a simple depth explanation:** CVA6 sees a mean 8.124-cycle age, unresolved older branches on 43.140% of predictions, and a rising C winner share at longer ages. These measured dynamics provide ample opportunity for SGF.
4. **Plausible but not isolated: event selection and aliasing differ across cores.** BTB gating, JAL history events, compressed-PC indexing, and stall handling change which patterns share counters. The counter-pair results are consistent with aliasing, but this experiment does not identify individual interfering branches or establish which policy difference dominates.

The next defensible research step would be an ablation that separates custom-core checkpoint training from speculative prediction history, followed by branch-pair alias tracing if needed. No such redesign or implementation is included here.

## Reproducibility

The requested aggregates are [cva6_characterization.csv](cva6_characterization.csv) and [cva6_characterization_summary.csv](cva6_characterization_summary.csv). The frozen analysis contract and custom-core audit are under [cva6_characterization_artifacts/](cva6_characterization_artifacts/). Raw 1.5 GB per-branch CSVs and the large RVFI traces remain in the isolated checkout at `/Users/satya_anandh/Developer/cva6-sgf-feasibility/verif/sgf_feasibility/build/performance/`.

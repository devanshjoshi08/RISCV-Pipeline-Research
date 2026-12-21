# Existing custom-core characterization audit

This note is a read-only audit for the CVA6 characterization. It does not add
custom-core measurements and does not change custom-core RTL.

## Existing measured evidence

The authoritative custom-core observer is
`tb/sgf_characterization_monitor.svh`; its runner and outputs are
`scripts/characterize_sgf.py`, `results_new/characterization.csv`,
`results_new/characterization_totals.csv`, and
`results_new/characterization_report.md`. The standalone B/C cycle results are
in `results_new/results.csv` and `results_new/analysis.csv`.

The observer runs **only the SGF design**. At each accepted conditional branch
it records the real SGF lookup and a non-mutating resolved-history shadow lookup
into the **same SGF-trained PHT and BTB**. The shadow is not the separately
trained baseline. It measures the immediate lookup consequence of choosing the
speculative versus resolved history on one fixed SGF execution/training stream.

Across the ten workloads, whole-program resolved-branch results are:

| Custom stage | Resolved branches | Disagreements | Disagreement rate | C/SGF wins | C win rate on disagreements | B-shadow wins | B-shadow win rate | Standalone full-suite C/B geomean |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 3,940,384 | 373,779 | 9.486% | 300,537 | 80.405% | 73,242 | 19.595% | 1.017565x |
| 7 | 3,940,384 | 321,565 | 8.161% | 250,802 | 77.994% | 70,763 | 22.006% | 1.016822x |
| 8 | 3,940,384 | 452,894 | 11.494% | 368,894 | 81.453% | 84,000 | 18.547% | 1.015334x |

The existing unresolved-depth strata are:

| Stage | Older unresolved conditionals | Resolved | Disagreement rate | Share of all disagreements | C win rate on disagreements | C accuracy | B-shadow accuracy |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0 | 2,807,684 | 2.099% | 15.765% | 68.414% | 84.615% | 83.842% |
| 6 | 1 | 1,020,082 | 26.508% | 72.343% | 82.055% | 88.022% | 71.028% |
| 6 | 2 | 76,564 | 58.051% | 11.891% | 86.264% | 86.549% | 44.445% |
| 6 | 3 | 36,054 | 0.006% | 0.001% | 100.000% | 100.000% | 99.994% |
| 7 | 0 | 3,199,424 | 2.335% | 23.232% | 68.526% | 86.123% | 85.258% |
| 7 | 1 | 630,118 | 32.145% | 62.989% | 79.686% | 82.996% | 63.911% |
| 7 | 2 | 75,273 | 58.864% | 13.779% | 86.222% | 86.338% | 43.694% |
| 7 | 3 | 35,569 | 0.000% | 0.000% | n/a | 100.000% | 100.000% |
| 8 | 0 | 3,204,185 | 2.894% | 20.478% | 69.542% | 86.001% | 84.870% |
| 8 | 1 | 627,375 | 50.450% | 69.886% | 84.277% | 82.113% | 47.528% |
| 8 | 2 | 73,256 | 59.575% | 9.636% | 86.279% | 87.511% | 44.284% |
| 8 | 3 | 35,568 | 0.000% | 0.000% | n/a | 100.000% | 100.000% |

Under the observer's definition, depth is the count of older accepted
conditional branches present in ID/EX1/EX2 immediately before prediction
capture, including an older branch resolving on that edge. Most disagreements
occur at depth one, and disagreement rises sharply at depths one and two. The
nonzero depth-zero disagreement is also material: 15.8%, 23.2%, and 20.5% of
all disagreements at stages 6, 7, and 8 respectively. Therefore unresolved
conditional depth alone does not account for the custom-core history gap.

The speculative and committed GHR values differ on 25.589%, 25.151%, and
25.073% of resolved branches at stages 6, 7, and 8. Conditional on different
GHR values, the direction lookups disagree 37.070%, 32.447%, and 45.839% of the
time. They never disagree when the two histories are equal, as asserted by the
observer.

The custom direction result is BTB-gated. BTB misses are 13.571% of resolved
branches and force both effective lookups to not-taken, so they produce zero
disagreements. Among BTB hits, disagreement rates are 10.975%, 9.442%, and
13.298% for stages 6, 7, and 8.

As a descriptive cross-workload calculation over the ten existing rows,
Pearson correlation between disagreement rate and standalone C/B speedup is
0.461, 0.207, and 0.381 for stages 6, 7, and 8; Spearman rank correlation is
0.685, 0.552, and 0.624. In contrast, Pearson correlation between C win rate
on disagreements and speedup is only 0.090, 0.053, and 0.108; Spearman is
-0.200, -0.150, and -0.333. These are exploratory, in-sample values with only
ten workloads. They suggest the frequency of opportunities is more associated
with custom-core speedup than the conditional winner percentage, which is high
for most workloads. They are not causal estimates.

The existing standalone speedups show that CVA6's neutral suite result is not
just a uniform scaling-down of the custom result. Several workloads reverse
sign:

| Workload | Custom stage 6 | Custom stage 7 | Custom stage 8 | CVA6 |
|---|---:|---:|---:|---:|
| branch-heavy | 1.033007x | 1.011357x | 1.014713x | 1.019043x |
| CoreMark | 1.030661x | 1.028073x | 1.025581x | 1.007282x |
| huffbench | 1.066388x | 1.079271x | 1.071617x | 0.983604x |
| crc32 | 0.999910x | 0.999918x | 0.999919x | 1.000001x |
| aha-mont64 | 1.013061x | 1.012473x | 1.012529x | 0.993560x |
| edn | 1.000000x | 1.000000x | 1.000000x | 1.000002x |
| matmult-int | 1.000043x | 1.000047x | 1.000041x | 1.000003x |
| nettle-aes | 1.001190x | 1.001051x | 1.000940x | 0.998028x |
| sglib-combined | 1.024093x | 1.027943x | 1.020664x | 1.000413x |
| statemate | 1.009292x | 1.010637x | 1.009379x | 0.985819x |

The strongest reversal is huffbench; aha-mont64, nettle-aes, and statemate
also change from custom-core gains to CVA6 regressions. CoreMark remains
positive but its gain is much smaller. These rows describe different RV32 and
RV64 binaries and cannot by themselves identify a microarchitectural cause.

## What is not measured

- Prediction-to-resolution age in cycles is absent. Pipeline stage number is
  not a measured dynamic age and should not substitute for it.
- The observer stores only a Boolean `history_diff`, not either history bit
  pattern or Hamming distance.
- `squashed` counts accepted conditional branches discarded before resolution.
  It does not identify branches that resolved and were later killed before
  retirement.
- The conditional miss counter is direction mismatch only. There is no
  direction-versus-target misprediction split in the characterization.
- The shadow has no independently trained table or execution trajectory.
  Shadow accuracy and C/B wins cannot be labeled as the accuracy of the actual
  standalone baseline.
- Characterization counts cover the whole program, while `results.csv` cycles,
  instructions, branches, and misses use benchmark-published measurement
  windows. Pairing their workload rows for correlation mixes windows.
- The custom RV32 and CVA6 RV64 binaries implement matched workload algorithms
  and inputs but do not have identical dynamic instruction streams. Compare
  rates and within-core B/C effects rather than raw cross-core counts.

## Mechanism differences that constrain attribution

The custom standalone baseline and SGF do not differ only in prediction
history. `rtl/branch_predictor.sv` trains at the live resolution-time GHR,
whereas `rtl/branch_predictor_sgf.sv` trains at the carried prediction-time
checkpoint. The current CVA6 B and C both train at their carried
prediction-time checkpoint. Consequently the custom standalone speedup
includes the combined effects of speculative history and corrected training
indexing; the CVA6 experiment isolates history freshness more closely.

Other source-level differences matter when interpreting the measurements:

- The custom hash uses word-aligned `PC[7:2]`; CVA6 uses compressed-aware
  `PC[6:1]`. The table geometry matches within each B/C pair, but cross-core
  aliasing patterns do not.
- The custom direction prediction and speculative shift require a BTB hit and
  conditional BTB type. CVA6 identifies conditionals by frontend predecode and
  applies the gshare lookup without that BTB-hit gate.
- The custom predictor's resolution update stream includes direct JAL as a
  taken history/PHT event, while the characterization depth excludes JAL.
  CVA6's matched gshare update population is resolved conditional branches.
- The custom speculative update has no explicit prediction-accept/stall input;
  its clocked shift condition is the current BTB-hit conditional lookup. The
  monitor, however, records a prediction only when the instruction advances
  into IF/ID. Repeated speculative shifts during a held fetch PC are therefore
  possible from the source semantics but are not counted separately in the
  existing CSV. This is a hypothesis requiring a counter before claiming it as
  an observed cause.

## Apples-to-apples use in the CVA6 report

Use two clearly separated comparisons:

1. **Paired-lookup characterization:** on one C execution/training stream,
   compare a speculative-history lookup with a resolved-history shadow lookup
   into that same C-trained PHT. Use identical prediction acceptance, resolved
   branch population, measurement window, depth definition, counter sampling,
   and correctness categories. This is directly comparable to the existing
   custom observer.
2. **Standalone performance:** compare actual B and C executions for cycles,
   misses, and speedup. This is the real performance result, but do not equate
   the B-shadow lookup with the actual B predictor after its table state and
   fetch trajectory diverge.

For cross-core tables, use direction decisions only, report target misses
separately, and define age as accepted prediction cycle through eligible
resolution cycle. State explicitly that custom-core dynamic age, eventual
post-resolution kill status, and benchmark-window-only shadow data are
unavailable in the existing characterization. A new custom-core simulation
observer would be required for exact age and kill comparisons; those values
must not be inferred from pipeline depth.

# Matched predictor parameter study

Simulation-only study of 15 settings × three pipeline depths × two designs × ten workloads: **900 completed runs and 450 matched pairs**. All instruction counts, branch counts, and published result words match within pairs and across settings for each pipeline depth. The 60 current-setting runs reproduce the existing Verilator results exactly. Canonical RTL and earlier results were preserved.

Settings are written **PHT entries / history bits / BTB entries**. RAS depth is always four; SGF `CONF_FILTER` is always zero.

| Question | Measured answer |
| --- | --- |
| Is the current 64/6/32 reasonable? | Yes, it is a reasonable compact simulation reference: the fastest tested SGF improves its full-suite score by only 0.400–0.434%, despite a 16× larger PHT. It is not cycle-optimal, and baseline benefits more from shorter history. Simulation alone cannot establish an area/timing optimum. |
| Best baseline overall? | 6-stage: 64/2/32 (+1.164% versus current baseline); 7-stage: 64/2/32 (+1.103% versus current baseline); 8-stage: 64/2/32 (+1.005% versus current baseline) |
| Best SGF overall? | 6-stage: 1024/10/32 (+0.434% versus current SGF); 7-stage: 1024/10/32 (+0.426% versus current SGF); 8-stage: 1024/10/32 (+0.400% versus current SGF) |
| Consistent SGF advantage at matched size? | Suite geomean is positive in 45/45 setting/stage combinations. Individual workloads can regress; every regression is listed below. |
| Sensitive to GHR/PHT size? | 6-stage matched advantage across all tested settings ranges from +0.634% to +2.022%; 7-stage matched advantage across all tested settings ranges from +0.531% to +2.053%; 8-stage matched advantage across all tested settings ranges from +0.460% to +1.888%. Fixed-PHT history rows separate history effects from PHT capacity. |
| Substantially above the current ~1.5–1.8%? | 6-stage peak +2.022% at 512/9/32 (current +1.757%); 7-stage peak +2.053% at 512/9/32 (current +1.682%); 8-stage peak +1.888% at 512/9/32 (current +1.533%). The increase is only 0.265/0.371/0.355 percentage points for stages 6/7/8, respectively: a modest absolute improvement, not a substantial jump. A larger SGF/baseline ratio is not necessarily the fastest SGF configuration. |

## Method and safe parameter scope

The source defaults are PHT64, BTB32 and RAS4 in `rtl/branch_predictor.sv` and `rtl/branch_predictor_sgf.sv`; history width is originally `$clog2(PHT_DEPTH)`. The leading baseline comments mention obsolete capacities; the declarations control this study. The native coupled sweep uses PHT16/32/64/128/256/512/1024 and history4/5/6/7/8/9/10. Independent history tests use PHT64 with history2/4/5/6, and PHT256 with history4/6/8. BTB tests use 16/32/64/128 entries at PHT64/history6. Duplicate settings are run once.

Only isolated snapshots change. A `HISTORY_BITS` parameter controls the existing history registers, shifts and SGF history ports. Shorter histories are explicitly zero-extended into the existing PC-XOR index; histories never exceed the index width, so no folding or new hash is introduced. All four checkpoint signals and the existing three checkpoint registers in each SGF top follow that width, including reset literals. Their enables, stage placement and recovery logic are unchanged. PHT counters remain two-bit saturating counters with their original initialization. Existing speculative/committed history update conditions and BTB behavior are preserved exactly. RAS capacity is not swept because pointers and interfaces are hard-coded to two bits. Confidence filtering is not swept because it changes predictor behavior.

Baseline and SGF have identical PHT, history length, BTB and RAS settings in every pair. SGF retains its existing extra speculative history and checkpoint state; matching capacity does not mean identical total implementation area.

The full current suite is taken directly from `scripts/run_sgf_evaluation.py:benchmarks()`: `bench_branch_heavy`, `coremark`, `aha-mont64`, `crc32`, `edn`, `huffbench`, `sglib-combined`, `statemate`, `matmult-int`, `nettle-aes`. Existing prebuilt instruction/data images, 4,096-word memories, reset sequence, halt rule and performance-counter windows are reused. No workload or input was selected after inspecting results.

CPI = cycles/instructions; MPKI = 1,000 × mispredictions/instructions; matched speedup = baseline cycles/SGF cycles. Each stage’s suite score is exp(mean(log(per-workload speedup))) over all ten equally weighted workloads. Same-design tuning scores compare the candidate against 64/6/32 of that same design and stage. We do not pool stages or sum cycles across unequal workloads. These are deterministic cycle simulations, so repeated identical runs would not provide independent statistical samples. Speedup assumes equal clock frequency; no synthesis, area, power or Fmax claim is made.

## Full-suite capacity results

Each cell is the percent change in the geomean speed ratio; positive is faster. “Baseline/current” and “SGF/current” rank absolute tuning benefit separately from the matched SGF advantage.

### 6-stage

| PHT/H/BTB | SGF / matched baseline | Baseline / current baseline | SGF / current SGF | Workload wins/ties/losses |
| --- | --- | --- | --- | --- |
| 16/4/32 | +1.351% | -0.250% | -0.647% | 6/0/4 |
| 32/5/32 | +1.767% | -0.302% | -0.292% | 7/1/2 |
| 64/2/32 | +0.634% | +1.164% | +0.048% | 5/3/2 |
| 64/4/32 | +1.547% | +0.093% | -0.113% | 7/0/3 |
| 64/5/32 | +1.771% | -0.115% | -0.101% | 6/0/4 |
| 64/6/16 | +1.640% | -0.149% | -0.263% | 8/1/1 |
| 64/6/32 (current) | +1.757% | +0.000% | +0.000% | 8/1/1 |
| 64/6/64 | +1.819% | +0.172% | +0.233% | 8/0/2 |
| 64/6/128 | +1.843% | +0.236% | +0.321% | 8/0/2 |
| 128/7/32 | +1.727% | +0.179% | +0.150% | 7/0/3 |
| 256/4/32 | +1.219% | +0.555% | +0.024% | 7/1/2 |
| 256/6/32 | +1.678% | +0.282% | +0.205% | 8/0/2 |
| 256/8/32 | +1.740% | +0.282% | +0.265% | 7/0/3 |
| 512/9/32 | +2.022% | +0.130% | +0.391% | 7/0/3 |
| 1024/10/32 | +1.788% | +0.402% | +0.434% | 7/0/3 |

### 7-stage

| PHT/H/BTB | SGF / matched baseline | Baseline / current baseline | SGF / current SGF | Workload wins/ties/losses |
| --- | --- | --- | --- | --- |
| 16/4/32 | +1.309% | -0.348% | -0.714% | 7/0/3 |
| 32/5/32 | +1.659% | -0.323% | -0.345% | 7/1/2 |
| 64/2/32 | +0.531% | +1.103% | -0.042% | 5/2/3 |
| 64/4/32 | +1.486% | +0.076% | -0.117% | 6/0/4 |
| 64/5/32 | +1.704% | -0.183% | -0.162% | 6/0/4 |
| 64/6/16 | +1.557% | -0.108% | -0.231% | 8/1/1 |
| 64/6/32 (current) | +1.682% | +0.000% | +0.000% | 8/1/1 |
| 64/6/64 | +1.714% | +0.154% | +0.185% | 8/1/1 |
| 64/6/128 | +1.729% | +0.197% | +0.243% | 8/1/1 |
| 128/7/32 | +1.780% | -0.037% | +0.060% | 7/0/3 |
| 256/4/32 | +1.057% | +0.636% | +0.018% | 8/1/1 |
| 256/6/32 | +1.682% | +0.156% | +0.156% | 8/0/2 |
| 256/8/32 | +1.774% | +0.134% | +0.225% | 7/0/3 |
| 512/9/32 | +2.053% | +0.020% | +0.385% | 7/0/3 |
| 1024/10/32 | +1.859% | +0.252% | +0.426% | 6/0/4 |

### 8-stage

| PHT/H/BTB | SGF / matched baseline | Baseline / current baseline | SGF / current SGF | Workload wins/ties/losses |
| --- | --- | --- | --- | --- |
| 16/4/32 | +1.205% | -0.340% | -0.662% | 7/0/3 |
| 32/5/32 | +1.615% | -0.302% | -0.222% | 7/1/2 |
| 64/2/32 | +0.460% | +1.005% | -0.063% | 5/2/3 |
| 64/4/32 | +1.265% | +0.039% | -0.225% | 6/0/4 |
| 64/5/32 | +1.519% | -0.177% | -0.191% | 6/0/4 |
| 64/6/16 | +1.463% | -0.096% | -0.165% | 8/1/1 |
| 64/6/32 (current) | +1.533% | +0.000% | +0.000% | 8/1/1 |
| 64/6/64 | +1.573% | +0.136% | +0.175% | 8/1/1 |
| 64/6/128 | +1.611% | +0.173% | +0.249% | 8/1/1 |
| 128/7/32 | +1.681% | -0.034% | +0.112% | 7/0/3 |
| 256/4/32 | +0.887% | +0.580% | -0.060% | 8/1/1 |
| 256/6/32 | +1.578% | +0.143% | +0.187% | 8/0/2 |
| 256/8/32 | +1.654% | +0.125% | +0.244% | 7/0/3 |
| 512/9/32 | +1.888% | +0.014% | +0.363% | 7/0/3 |
| 1024/10/32 | +1.710% | +0.226% | +0.400% | 6/0/4 |

## Sensitivity interpretation

With native coupled PHT/history sizing (BTB32), SGF gains remain positive from PHT16 through PHT1024. They are not monotonic: matched gain peaks at PHT512/history9, then decreases at PHT1024/history10, even though PHT1024 gives the best SGF cycle score. Increasing table size can help both designs and therefore need not increase their performance ratio.

At fixed PHT64/BTB32, history2 reduces SGF’s matched geomean advantage to 0.634%, 0.531% and 0.460% across stages 6/7/8, versus 1.757%, 1.682% and 1.533% at history6. This mainly reflects a stronger baseline: history2 improves baseline by about 1.0–1.2%, while SGF is nearly unchanged versus its current setting. At fixed PHT256, increasing history4 → history6 → history8 increases SGF’s matched advantage at every stage (6-stage: 1.219% → 1.678% → 1.740%; 7-stage: 1.057% → 1.682% → 1.774%; 8-stage: 0.887% → 1.578% → 1.654%). Thus the advantage persists, but its magnitude is meaningfully history-sensitive.

With PHT64/history6 fixed, increasing BTB16 → 32 → 64 → 128 gives small, monotonic full-suite cycle improvements in both designs and small increases in SGF’s relative benefit. BTB128 improves SGF over current by only 0.321%, 0.243% and 0.249%. These tests isolate BTB capacity; the matrix is not a full factorial search of PHT/history/BTB combinations.

Every tested setting has at least one workload regression. The largest matched slowdown is about 1.905% on `bench_branch_heavy` at 64/2/32 in the 6-stage pipeline. Larger histories also introduce tiny regressions in workloads such as `edn` and `matmult-int`, and PHT1024 makes `bench_branch_heavy` slower than its matched baseline at stages 7 and 8. A positive suite geomean does not imply a per-workload guarantee.

## Best cycle configurations and tuning regressions

“Best” here means the highest full-suite same-design geomean among this finite matrix, with no area constraint. It is not a global optimum. The best baseline and best SGF may use different capacities; comparing those two directly is not evidence of a matched-capacity SGF benefit.

| Stage | Design | Best PHT/H/BTB | Geomean versus current same design | Workloads slower than current same design |
| --- | --- | --- | --- | --- |
| 6 | baseline | 64/2/32 | +1.164% | aha-mont64 -0.825%; edn -0.054% |
| 6 | sgf | 1024/10/32 | +0.434% | bench_branch_heavy -0.909%; crc32 -0.001%; statemate -0.000349% |
| 7 | baseline | 64/2/32 | +1.103% | aha-mont64 -1.611%; edn -0.067% |
| 7 | sgf | 1024/10/32 | +0.426% | bench_branch_heavy -0.973%; crc32 -0.001%; statemate -0.000341% |
| 8 | baseline | 64/2/32 | +1.005% | aha-mont64 -1.608%; edn -0.061% |
| 8 | sgf | 1024/10/32 | +0.400% | bench_branch_heavy -1.183%; crc32 -0.000478%; statemate -0.000301% |

## Every matched SGF workload regression

Negative values below mean SGF takes more cycles than the baseline with exactly the same setting. Ties are not regressions. Tiny regressions are retained rather than rounded away during selection. The CSV contains every workload, including wins and ties, along with cycles, instruction/branch counts, mispredictions, MPKI, CPI and result words.

| PHT/H/BTB | Stage | Regressions versus matched baseline |
| --- | --- | --- |
| 16/4/32 | 6 | crc32 -0.009%; edn -0.005%; nettle-aes -0.193%; statemate -0.230% |
| 16/4/32 | 7 | crc32 -0.008%; edn -0.005%; nettle-aes -0.060% |
| 16/4/32 | 8 | crc32 -0.008%; edn -0.004%; nettle-aes -0.053% |
| 32/5/32 | 6 | crc32 -0.009%; nettle-aes -0.048% |
| 32/5/32 | 7 | crc32 -0.008%; nettle-aes -0.047% |
| 32/5/32 | 8 | crc32 -0.008%; nettle-aes -0.033% |
| 64/2/32 | 6 | bench_branch_heavy -1.905%; crc32 -0.000054% |
| 64/2/32 | 7 | bench_branch_heavy -1.707%; crc32 -0.000066%; nettle-aes -0.001% |
| 64/2/32 | 8 | bench_branch_heavy -1.789%; crc32 -0.000064%; nettle-aes -0.001% |
| 64/4/32 | 6 | crc32 -0.009%; edn -0.000181%; nettle-aes -0.134% |
| 64/4/32 | 7 | crc32 -0.008%; edn -0.000170%; nettle-aes -0.066%; statemate -0.211% |
| 64/4/32 | 8 | crc32 -0.008%; edn -0.000154%; nettle-aes -0.059%; statemate -0.186% |
| 64/5/32 | 6 | crc32 -0.009%; edn -0.000181%; matmult-int -0.000121%; nettle-aes -0.047% |
| 64/5/32 | 7 | crc32 -0.008%; edn -0.000170%; matmult-int -0.000129%; nettle-aes -0.043% |
| 64/5/32 | 8 | crc32 -0.008%; edn -0.000155%; matmult-int -0.000113%; nettle-aes -0.047% |
| 64/6/16 | 6 | crc32 -0.009% |
| 64/6/16 | 7 | crc32 -0.008% |
| 64/6/16 | 8 | crc32 -0.008% |
| 64/6/32 | 6 | crc32 -0.009% |
| 64/6/32 | 7 | crc32 -0.008% |
| 64/6/32 | 8 | crc32 -0.008% |
| 64/6/64 | 6 | crc32 -0.009%; edn -0.005% |
| 64/6/64 | 7 | crc32 -0.008% |
| 64/6/64 | 8 | crc32 -0.008% |
| 64/6/128 | 6 | crc32 -0.009%; edn -0.005% |
| 64/6/128 | 7 | crc32 -0.008% |
| 64/6/128 | 8 | crc32 -0.008% |
| 128/7/32 | 6 | crc32 -0.009%; edn -0.000121%; matmult-int -0.000302% |
| 128/7/32 | 7 | crc32 -0.008%; edn -0.000113%; matmult-int -0.000295% |
| 128/7/32 | 8 | crc32 -0.008%; edn -0.000103%; matmult-int -0.000259% |
| 256/4/32 | 6 | crc32 -0.009%; matmult-int -0.000060% |
| 256/4/32 | 7 | crc32 -0.008% |
| 256/4/32 | 8 | crc32 -0.008% |
| 256/6/32 | 6 | crc32 -0.009%; edn -0.000121% |
| 256/6/32 | 7 | crc32 -0.008%; edn -0.000113% |
| 256/6/32 | 8 | crc32 -0.008%; edn -0.000103% |
| 256/8/32 | 6 | crc32 -0.009%; edn -0.000242%; matmult-int -0.000241% |
| 256/8/32 | 7 | crc32 -0.008%; edn -0.000226%; matmult-int -0.000240% |
| 256/8/32 | 8 | crc32 -0.008%; edn -0.000206%; matmult-int -0.000211% |
| 512/9/32 | 6 | crc32 -0.009%; edn -0.000302%; matmult-int -0.001% |
| 512/9/32 | 7 | crc32 -0.008%; edn -0.000283%; matmult-int -0.001% |
| 512/9/32 | 8 | crc32 -0.008%; edn -0.000258%; matmult-int -0.001% |
| 1024/10/32 | 6 | crc32 -0.009%; edn -0.000302%; matmult-int -0.001% |
| 1024/10/32 | 7 | bench_branch_heavy -0.435%; crc32 -0.008%; edn -0.000283%; matmult-int -0.001% |
| 1024/10/32 | 8 | bench_branch_heavy -0.291%; crc32 -0.008%; edn -0.000258%; matmult-int -0.001% |

## Evidence and limits

Checks establish equality of the existing benchmark-published instruction counts, branch counts and `dmem[4]` result word, not formal architectural equivalence or a full memory comparison. In particular, CoreMark publishes its iteration count in this word, so the CSV’s inherited `checksum` field is not a CoreMark CRC. No stronger correctness claim is implied. All configurations completed without timeout or missing result records.

Simulator: Verilator 5.052 2026-09-05 rev vUNKNOWN-built20260905. The new matrix was run with Verilator; existing canonical Icarus/Verilator cross-checks are historical supporting evidence, not a second-simulator sweep of these new settings. Snapshot diffs and compiler logs are retained for review.

Reproduce from the repository root:

```sh
python3 results_new/parameter_sweep_study/run_sweep.py --jobs 4
python3 results_new/parameter_sweep_study/verify_outputs.py
python3 results_new/parameter_sweep_study/write_report.py
```

Study artifacts: `parameter_sweep_study/manifest.json` records source/image hashes and configuration identity; `snapshots/*/snapshot.diff` records every RTL adaptation; `logs/` contains compiler and simulation outputs; `raw_results.json` preserves measured rows; `validation.json` records pair checks and source preservation. `preexisting_tracked_hashes.json` and `preservation_audit.json` cover all previously tracked files. The CSV repeats the pair-level `matched_sgf_speedup` on both design rows; `speedup_over_current_same_design` is specific to each row’s design. No canonical configuration was selected or installed.

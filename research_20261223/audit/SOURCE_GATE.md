# Branch and timing eligibility of 64-byte x86 streams

The [DPC4 data collection](https://github.com/CMU-SAFARI/DPC4/blob/main/README.md) includes converted Google traces named gtrace_v2 in 64-byte ChampSim format. The suffix does not imply the unrelated 512-byte ChampSim2 format. The [LLBP archive](https://zenodo.org/records/13133243) contains full-system gem5 traces and four converted Google workloads. Treat the latter as related to the same-name DPC4 inputs. Do not project Pin register aliases onto either collection.

The audit streams every available compressed prefix to count complete records, ignoring partial final bytes. It studies the first 2.4M instructions plus one successor using the pinned [DPC4 branch decoder](https://github.com/CMU-SAFARI/ChampSim/blob/6513c5c45212ca677a9f046a51f278a70b0360f0/inc/instruction.h#L133-L188). A separate register predicate agrees on every conditional. Counts below pool 12 DPC4 Google or 14 LLBP windows. Four additional LLBP extended prefixes have the same starts and are not additional observations.

| Diagnostic | Google | LLBP |
|---|---:|---:|
| Minimum complete records | 3,212,902 | 3,052,432 |
| Conditional branches | 4,363,252 | 4,619,685 |
| Writes to flag ID 25 | 9,323,887 | 0 |
| Conditionals with no previous flag writer | 1 | 4,619,685 |
| Same-PC conditional direction changes with no flag redefinition | 2 | 282,300 |
| Marked branches missing IP destination | 0 | 6,621 |
| Taken indicators overridden by decoder | 0 | 5,484 |
| Not-taken successor outside next 1–15 bytes | 48 | 76 |
| Conditional PCs with unstable direction-specific successor | 40 | 32 |
| Distinct conditional PCs sharing low 32 bits within a trace | 0 | 0 |

**Use DPC4 Google for comparative simulated timing with stated trace limits.** Every conditional has a flags and IP source and no extra data register. The previous instruction produced flags 4,086,111 times. The flag writer read memory 852,212 times. Only 57,351 conditionals follow an IP write newer than the most recent flags write. Data sources appear in the 100–187 range. A broad test of loads with no intervening base writer saw address changes, but a stricter one-source one-destination test with both IDs in 100–115, distinct destination, no repeated PC, memory write or detected discontinuity yielded zero contradictions over 343,746 eligible pairs. This is a consistency probe and leaves possible omissions elsewhere open. Merced and Yankee have 3,140 and 1,879 PCs with both outcomes and zero unstable sites. Whiskey has 224 mixed sites and Arizona only 47. Count Sierra slices as one workload family. Of 2,467 non-overlapping Sierra 6 blocks of 128 conditionals with at least 16 PCs, 438 appear in Sierra 4 with all relative PCs and directions identical. Among the cross-collection same-name Google comparisons, no similarly diverse block matched, but shared provenance remains.

**Limit LLBP to recorded-stream direction studies.** All 14 have no flags definitions in the tested windows, including the four Google conversions which also omit normal destination registers beyond SP and IP. The 1,696,977 high-half conditional PCs counted dynamically, and a repeated kernel route described in `CHECKPOINT.md`, require separate treatment. Do not interpret availability or speedup on this corpus without a repaired source.

## Timing cautions

* [DPC4 main](https://github.com/CMU-SAFARI/ChampSim/blob/6513c5c45212ca677a9f046a51f278a70b0360f0/src/main.cc#L130-L135) enables repetition under an explicit instruction count. Materialize complete records and retain margin past the measured endpoint for the trace reader, lookahead and pipeline. The project uses 8,192 records of margin. Check that execution never wraps.
* [Branch targets](https://github.com/CMU-SAFARI/ChampSim/blob/6513c5c45212ca677a9f046a51f278a70b0360f0/src/tracereader.cc#L29-L33) are next PC only for taken branches. The not-taken value is zero. Never treat zero as the true target for backward history. The previous-taken direction map used in earlier tests is unbounded.
* [O3_CPU](https://github.com/CMU-SAFARI/ChampSim/blob/6513c5c45212ca677a9f046a51f278a70b0360f0/src/ooo_cpu.cc#L148-L207) consults the predictor before filtering actual branches and reports branch outcomes immediately, even though mispredictions can stall fetch until execution. For delayed training, separate speculative history from any table updates and verify the callbacks. Check raw conditional direction errors, target-only events and combined misses. BTB always-taken forces predicted direction. The decode path releases certain target-only events earlier than the DIB-hit path. IP register readiness is also modeled as a data dependence.
* Use the unscheduled-only capacity guard documented in `REG_RESULTS.md`. The simulator clears source and destination IDs on warmup initialization. Score the same dynamic instruction interval in both runs and separate fetch tail and speculative end effects.

## Reproduction

Run `python3 -B source_gate.py --overlap replay_overlap.csv >replay_sources.csv` from this directory with the prepared DPC4 source and archived prefix manifests. Compare to `source_overlap_refined.csv` and `source_gate_refined.csv`. The first-pass `source_gate.csv` has the same common fields and fewer dependency checks. The first-pass overlap hash included the transition into each block. The revised form uses only the 128 outcomes and 127 within-block PC differences, then directly validates every matched sequence. Counts are asymmetric because aligned non-overlapping source blocks are matched against sliding destination windows. No input files are modified.

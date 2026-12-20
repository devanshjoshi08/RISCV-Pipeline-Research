# E12 design and evidence checks

The training controls use the same [pinned RSD](https://github.com/rsd-devel/rsd/tree/3ac575a1b997d826173ef9e7c890a5a1a1a94f32) as the preceding experiments. [build.sh](build.sh) applies the original probes, corrected tagged predictor and E10 jump switch in a fresh directory. Every E12 run uses the original jump rule (mode 0), includes startup, and leaves the two-lane history logic unchanged. The two memory settings are native learning and the earlier rotating clear. A busy write slot can skip a clear.

## Comparisons fixed before the six new programs

The five existing programs serve as exploratory tests. We run 13 configurations on both memory settings per image, including archived controls. On the [six additional programs](../holdout/SELECTION.md) the primary comparison is queued, refreshed g10 against queued, refreshed tagged with its fetch provider retained. Run it with both memory settings. The exploratory result for PC-only on sglib-combined motivated two additional direct controls, queued refreshed PC-only and g6, on all six programs under native learning. This grid of 36 runs was specified before launching the holdout. Report all results, one original layout and input per program. The geometric mean weights programs equally. Selecting the fastest direct predictor separately for each program provides a hindsight comparison, beyond what a single fixed predictor can claim.

| CSV service | Direct predictor | Tagged predictor |
|---|---|---|
| 0 | Original one-event service using the saved fetch counter | Original optimistic two-event service with current provider |
| 1 | One event per cycle maximum, refreshing the counter at write time | Same event scheduling, current counter in current or saved provider |
| 2 | Up to two fresh counter updates in execution-lane order | Two updates, saved provider. Service 0 already supplies the current-provider comparison |

**Direct predictors.** A table of 2,048 two-bit counters uses PC indexing with 0, 6 or 10 active history bits. A saved fetch value in service 0 can be stale. Service 1 reuses the existing shadow table reread at each physical write. Service 2 uses a separate simulated table driven by the same read addresses, with predictions captured before any writes on that edge. Lane 1 observes lane 0's update when both write the same index. In the original queued path, a new write has priority over an older queued write. A second simultaneous result waits for a free edge. Refreshing an old queued result uses its original direction against the current table value and preserves this arbitration.

**Tagged predictor.** The [existing model](../experiments/tagged.svh) has a 512-counter base and three 128-entry banks tagged by histories of 2, 5 and 10 bits. It has 4,096 nominal table bits like each direct predictor. A provider is the bank with the longest matching history or the base on a miss. The two-bit saved provider identifier travels through the branch pipeline. Where saved_provider is 1, use that bank at service, skip training if its tag no longer matches, and always train the base if the base was selected at fetch. Same-tag replacement is undetectable. Where saved_provider is 0, select the provider again when serviced. In both variants the counter, alternate direction, usefulness and allocation conditions use current table state. This test changes provider identity, with no claim of fully reproducing a prediction-time TAGE update.

[Service logic](service.svh) uses RSD's queue selection, head, tail and capacity of 32 in the matched single-event case. A simulation-only parallel payload carries PC, history, direction and provider. Service 2 and the original tagged case bypass this queue. The original gshare RAM and queue still run as instrumentation when another path supplies predictions. Their writes are excluded from the selected path's service totals. The design charges no latency or area for metadata, refreshed reads or parallel access. A tagged training event may access several banks. Equal training-event bandwidth leaves different physical port and logic costs. Comparisons against g10 cannot isolate history diversity from tags, base-table structure, aliasing, allocation or update rules.

## Counter interpretation

- Training requests include all valid writeback branch results, including jumps and speculative traffic. The checker requires accepted = serviced + pending and zero queue overflow. It reports queued requests and peak occupancy. A serviced request with an evicted saved provider increments provider_skipped. Provider_changed counts a difference between fetch-time and current bank identifiers, including changes that preserve both valid entries.
- For queued direct tests, counter_diff counts writes where the fetch-based candidate differs from refreshing at service. threshold_diff counts those with a different direction bit. These discrepancies can include overwritten intermediate counter progress. They measure neither lost queue records nor later program-level prediction changes.
- [The retirement probe](retired.svh) matches integer writeback to branch retirement by the 10-bit serial and PC, consuming the record once. It checks for unmatched commits. Direction errors compare resolved and predicted directions on retired conditionals, including BTB misses. Target-only errors and retired jump errors are separate. The predictor information reaching execution already reflects decode corrections. Both jump columns end immediately before the terminal self-jump at 0x1004 because the monitor ends before the next observer edge. Total retired instructions include that terminal instruction. Conditional counts are unaffected.
- icache_miss_events is the simulator’s existing instruction-cache counter. [FetchStage.sv](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/Pipeline/FetchStage/FetchStage.sv#L63) counts a begin-stall event with valid lane zero and no lane-zero hit. This can include speculative traffic. It does not measure lost cycles or unique cache lines.
- [The independent opcode count](count_reference.py) uses Unicorn 2.1.4 through the same boundary. The runner checks the image digest, 32 final GPRs, goal PC, unused FP dump, instruction total, conditional total and jump total. Exact reruns of the 40 original control rows also check cycles, recoveries, decode flushes, erases and tagged statistics. These checks do not establish full trace equivalence, hardware timing or general ISA compliance.

## Reproduction

From this folder, pass the two image directories produced by [the original workload script](../workloads/run.py) and [the additional workload script](../holdout/prepare.py). Use the existing Verilator and RISC-V toolchain described in [the parent README](../README.md). Set UNICORN_PYTHON to a Python 3.11+ interpreter with Unicorn if needed. Set RSD_SOURCE to a local git mirror to avoid fetching the pinned revision over the network.

```sh
JOBS=2 bash reproduce.sh /path/to/original-images /path/to/additional-images
```

To audit the numerical summaries alone, use Python's standard library.

```sh
python3 -B analyze.py | cmp - analysis.txt
python3 -B holdout.py | cmp - held-results.txt
```

Codex subagent work. This is an internal simulation study and requires independent human review.

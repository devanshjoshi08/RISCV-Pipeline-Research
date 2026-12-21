# Can a speculative load be retried before its result escapes?

**Stop the original proposal on this suite.** SoomRV sometimes detects a store/load conflict while the load is already being retried or is still in a delayed issue register. Those cases explain only 31 of 4,115 accepted memory-order redirects (0.75%). None of the 68 programs reaches 0.1 such events per thousand retired instructions. There are no disjoint-byte-only redirects.

A different, exploratory window is much larger. In **2,252 cases (54.73%)** a single conflicting ordinary load has valid, available data at the load result buffer input on the same edge as the store hazard, with no competing store hazard, outstanding redirect or integer redirect offer. This is the last point at which inhibiting a result and requesting local retry might preserve independent work. The finding is a coincidence in the native RTL. It does not establish that killing this result would be correct or faster.

[Plan and amendment](PLAN.md) · [Per-program data](programs.csv) · [Totals](summary.csv) · [Recorded replay output](logs.json.xz)

| Images | Active | Retired | Memory redirects | Original candidates | Exploratory candidates | Exploratory per 1,000 retired |
|---|---:|---:|---:|---:|---:|---:|
| Earlier 45 | 7 | 22,630,716 | 3,154 | 29 | 1,666 | 0.0736 |
| Next 9 | 2 | 4,309,056 | 7 | 0 | 3 | 0.0007 |
| Next 8 | 4 | 4,897,756 | 861 | 2 | 535 | 0.1092 |
| Longer 6 | 1 | 19,099,946 | 93 | 0 | 48 | 0.0025 |
| All 68 | 14 | 50,937,474 | 4,115 | 31 | 2,252 | 0.0442 |
| Excluding recursion | 13 | 50,539,920 | 1,322 | 31 | 859 | 0.0170 |

The original cases comprise 22 delayed loads (only one actually stalled that edge) and nine negative acknowledgements. In 2,280 redirects all offending loads instead reach result admission with available data. The exploratory exclusions reduce this to 2,252. Five programs reach 0.1 per thousand individually, including fannkuch (304 cases), fastlz (160), sglib-combined (144) and tlsf (71). Recursion alone contributes 1,393. At an illustrative 20 cycles saved per candidate and no overhead, totals correspond to 0.002% of observed cycles for the original idea and 0.144% for the exploratory one, falling to 0.055% for the latter without recursion. This arithmetic uses pooled counts. It is neither a measured benefit nor an upper bound. The exploratory aggregate threshold was set after seeing the denominator. Even eliminating every observed memory redirect only reaches 0.081 redirects per thousand. The low incidence is a limitation of this corpus for the question.

## Observation and interpretation

The [RSD intervention](../../tc/admission/memory/README.md) changed a learned load-PC wait bit. The [confirmation filter](../../tc/second/memory/README.md) changed training. This screen holds the native SoomRV predictor, speculation and recovery policy fixed. It asks what has actually reached the execution pipeline at the instant a hazard is accepted. The [load buffer](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/LoadBuffer.sv#L170-L190) compares older stores against issued younger loads and [redirects from the store](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/LoadBuffer.sv#L302-L347). A byte store can conservatively match a halfword load on the other half of the same word. Load issue is recorded [before some retries](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/LoadBuffer.sv#L384-L505).

The [observer](probe.hpp) samples settled state immediately before the rising edge. It retains the load-buffer store offer, rebuilds its conflict mask from actual issued, valid, age, address and width fields, and checks byte overlap separately. It matches the next registered [selector](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchSelector.sv#L19-L57) winner to the original monitor's memory redirect by sequence number. One event can have multiple claimants (423 here). Count once and require every claimant to qualify. Pending and arbitrating loads are matched by instruction sequence, buffer slot, size and address. The second capture also verifies result validity, sequence number, address, size and destination tag. Each MATCH line records cycle, store PC, first matching slot's load PC and sequence distance, five masks (claimants, disjoint, delayed, stalled, NACK), admitted mask, additional conflicting stores, previous redirect, ordinary data-ready mask and integer rival. PCs are speculative observations, never proof of retirement.

## Prior work and falsification

- [XiangShan's LSU documentation](https://docs.xiangshan.cc/projects/design/en/kunminghu-v2r2a/memblock/LSU/) is close implementation precedent. It checks in-flight loads against store addresses in the pipeline, lists the StoreUnit violation cause C_NK among replay reasons, and separately recovers from LoadQueueRAW violations by rollback. Generic local replay is already established. [Kim and Ros, HPCA 2024](https://webs.um.es/aros/papers/pdfs/sskim-hpca24.pdf) instead predict the relevant store distance from the execution path. [Panayi et al., 2026 preprint](https://arxiv.org/abs/2604.08445) address excessive predictor working sets on small cores. These results motivate checking both actual rollback frequency and interference when comparing a future design to predictor-based controls.
- The narrow next question would be whether a low-cost **result-admission veto** can use an existing [LSU negative acknowledgement](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/LoadStoreUnit.sv#L671-L698) while preserving all independent work. The [load result buffer](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/LoadResultBuffer.sv#L38-L54) can pass incoming data directly to its output logic, including flags that wake dependents. A safe prototype must block both enqueue and bypass, preserve unrelated dequeues, prevent premature wakeups and ROB completion, and retry after correct store forwarding is possible. Retain the ordinary flush on ambiguity, generation reuse, multiple hazards, atomics, MMIO and recovery races. Prove progress and check the combinational store-to-issue path. A stale value escaping or repeated self-replay falsifies the mechanism.
- **Decision.** The post hoc window warrants a directed test if a core owner needs this specific path. Defer a broader research claim until independent workloads show sustained incidence, a hardware implementation beats replay and predictor controls, and timing costs fit the benefit. All applications here were previously exposed.

## Reproduction

Run `python3 -B check.py` here with standard Python. It verifies all 68 archived native summaries, the 14 complete active logs byte-for-byte after removing observation lines, and both CSVs. The 54 runs with zero accepted events are inherited controls. Two single-thread passes on the 14 active images agreed on every common field. The extended observer initially failed an assertion on the packed load-size position. Moving the slice to bits 20–19 to match LoadResUOp fixed it before the complete second pass.

For a fresh observation, use the existing [raw-only native build](../../tc/second/core/README.md) of SoomRV e680967754fc79d727e9919011e5cdcaee2cdb25 with Verilator 5.052 and Clang. Supply the four batch directories corresponding to [inputs](../../tc/second/inputs/README.md), [newapps](../../tc/second/newapps/README.md), [finalapps](../../tc/second/finalapps/README.md) and [cross apps](../../tc/cross/apps/README.md). Only the driver is recompiled. The observer relies on this generated field layout. Use a fresh output path.

```sh
bash link.sh "$NATIVE" "$OUT"
nice -n 15 python3 -B run.py "$OUT/observe" "$OUT/logs" "$OLD" "$NEW" "$EIGHT" "$LONG"
python3 -B check.py --logs "$OUT/logs"
```

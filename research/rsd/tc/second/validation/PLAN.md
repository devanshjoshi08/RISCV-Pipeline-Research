# Final SoomRV application transfer test

Use every functionally eligible program from the [frozen selection](../newapps/SELECTION.md) under its size and test criteria. The ten candidates were selected by the independent workload evaluator, without seeing results. This test is program-disjoint from all 45 earlier applications, but includes other programs from a familiar source suite. Do not tune on the new suite. Archive every success or failure. A failing program is a validation gap requiring investigation. Each independent program counts once, regardless of repeat count. These compact bare-metal programs do not sample server footprints.

Freeze before looking at any of these RTL results. Compare the following hardware and simulation choices already defined on the 45 prior images.

1. Separate native, raw, long, joint and projection from the original [second-core plan](../PLAN.md). Joint versus raw is primary. Require identical native and raw logs after removing mode IDs.
2. Corrected speculative trip baseline from [guard.py](../loop/guard.py), with half-sized bimodal table. Use base, exit-only and full rules each under raw and joint histories. The primary contrasts are joint versus raw within the full rule, and ordinary joint versus the full dedicated loop rule on raw. Compare to exit-only as well. Do not pick the better loop rule after seeing a workload.
3. Preserve the failure of the sparse projection family on all 45 exposed workloads. Omit those discarded mechanisms here. No changes to predictors, clocks, timeouts or functional checks. The parallel update implementation is checked by exhaustive equivalence separately.

Report the same total, program, leave-one-out and startup metrics as the 45-program study. Inspect the signs, transfer of improvements and losses relative to both controls. No general speed claim from one program, a single fixed-cycle average, or a timing estimate for isolated logic.

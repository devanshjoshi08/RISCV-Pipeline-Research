# Out-of-order branch prediction and speculation

**20 December 2026 · Research active · IEEE Transactions on Computers manuscript on hold**

[Experiment log](LOG.md) · [Reproduction](README.md) · [Modern comparisons](modern/README.md) · [Past alternatives](../horizon/DASHBOARD.md) · [Closed history study](../tc/DASHBOARD.md)

**Decision.** Preserve the history encoding and stop refining it. Its 0.04735% gain on six longer RV32 applications reversed on the original 45, its routed timing margin was inadequate, and it lost all 15 retention variants. This round found two important simulation issues. No novel mechanism has yet delivered a reproducible improvement against competitive predictors at matched hardware cost.

| Finding | Evidence and consequence |
|---|---|
| Calendar defect | [Reference scheduling](scheduler/README.md) admitted up to 32 demand operations on eight memory lanes in one tick. The repaired calendar passed 800,006 regression checks and removed measured oversubscription. One workload changed sign. Prior evidence remains intact. |
| Training identity | [A full integer window](modern/audit/README.md) had 268,503 mismatched prediction records in 293,144 execution callbacks in the released PIP build. Correcting identity saved 0.36% and 0.37% pooled cycles. Against a correctly ordered [FIFO control](modern/timing.csv), the difference fell below 0.07% and reversed. Treat pairing as baseline correctness. |
| Shared errors | The two sizes of TAGE-SC-L and the keyed idiom-disabled ensemble share 88.3% and 83.0% of small TAGE's late-miss charges. A [perceptron-only check](modern/README.md) reduces overlap to 82.4% and 73.3% and fails category breadth. Overlap exceeds the within-phase baseline. Recoverable direction information is unproven. |
| Memory and branch interaction | [Hindsight load selection](leverage/README.md) showed room. [Transfer](credit/README.md) failed. Even unrestricted last-address and stride [forecasts](launch/README.md) saved only 1.08% and 2.16% of local late-miss delay. Neither figure measures processor speed. |
| Other rejected routes | [Ready arithmetic](rv/README.md), [masked values](mask/README.md), [waiting for non-resolution](waiting/README.md), [split-bank reads](ports/README.md) and [training-record pressure](records/README.md) failed controls. Four address reconstructions [matched exactly](replay/README.md) on one window, with unresolved bandwidth costs. |

**Best positive control.** The [matched demand replay](equal/README.md) still saves 0.602% of simulated cycles by assigning perfect answers to expensive sites instead of frequent mistakes. It uses hindsight and has no practical prediction source. No processor speedup follows.

**Next experiment.** Test recovery on executable RISC-V with actual squashed instructions. Measure how often a result computed before a direction flush is independently usable on the resumed path. Require equivalent inputs, sufficient lead over ordinary re-execution and material savings after an ideal filter. Compare against ordinary re-fetch, existing bypasses and prior selective recovery before considering hardware. Exclude the already tested short predication and restart-tag cases. A correct-path CBP trace cannot support this test.

**Remaining blockers.** All 18 CBP windows are now exposed and media shares substantial code. Some predictor source expressions have [compiler-dependent behavior](modern/portability/README.md). Positive candidates need fresh programs, causal RTL or cycle validation, competitive matched budgets, timing and area, and an independent novelty and correctness review. No experiment is left running in this snapshot.

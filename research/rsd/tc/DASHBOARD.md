# History encoding research dashboard

**Decision — hold the submission.** The narrow state bound survives independent review, while the frozen refinement loses on 10 of 11 new out-of-order RISC-V programs. Manuscript work is on hold.

[Plan](PLAN.md) · [Priority](PRIOR.md) · [New workload checks](unseen/README.md) · [Theory](theory/README.md) · [Experimental controls](run/PLAN.md)

| Question | Current evidence |
|---|---|
| What works? | One 30-bit word recovers 29 recent updater bits and capped length 157 for compatible periods under padded reset. Six conditional wire assignments repair a specific fold collision class. |
| How much does it help? | P12 vs raw TAGE uses 0.978% fewer cycles on the 26 development programs but 0.254% more on 11 new programs. Both are geometric means of paired cycle ratios. |
| What failed? | P12 loses to a matched dedicated loop baseline on development. The same new programs improve in immediate trace replay, then regress in RSD. The published TAGE-SC-L adaptation also regresses. |
| What transfers? | Accuracy increases across 57 new x86 regions at three table sizes. The comparison with a loop table is fragile. These are additional regions of 16 known applications. |
| What costs? | Global-route P12 area rises 0.90% in the predictor block. The internal typical path would require a 1.026% cycle reduction to break even. Slow setup and electrical checks still fail. |
| In progress | Same-trajectory diagnosis, alternative BTB admission, corrected iteration-count sensitivity, final route checks and matched loop combinations. |
| Next decision | Determine whether real code frequently exercises the proven benefit and whether any incremental gain survives the full matched controls. Reject a speed claim that depends on the original programs or an ideal trace. |

No FPGA work or manuscript changes. Prior [research evidence](../DASHBOARD.md) remains frozen.

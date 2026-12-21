# Research archive

**Paused for partner review.** The [handoff dashboard](rsd/handoff/README.md) gives the current status. Earlier plans and dashboards capture decisions at the time of each experiment.

For the shortest review, open the [one-page brief](../output/pdf/Research-Brief.pdf), then read pages 10-13 of the [full report](../output/pdf/Research-Handoff.pdf). The [review kit](../output/pdf/Research-Review-Kit.zip) includes the evidence browser and portable checks. Extract it before opening Evidence/index.html.

## Evidence map

| Area | Evidence | How to interpret it |
| --- | --- | --- |
| Original pipeline | [SGF and CVA6 index](../results_new/README.md) · [Factorial comparison](../results_new/sgf_factorial_ablation_report.md) | Separate the effect of fresher history from the choice of counter to train. |
| Branch and memory prediction | [Sort](rsd/RESULTS.md) · [GSM](rsd/tc/admission/memory/README.md) · [Trigger](rsd/tc/admission/memory/trigger/README.md) · [Other programs](rsd/tc/admission/memory/single/README.md) | A discarded pair in sort and a real load replay in GSM can both influence later scheduling. The causal cases do not establish a general optimization. |
| Encoding | [Capacity proof](rsd/tc/theory/README.md) · [Review](rsd/tc/referee/README.md) · [Decision](rsd/tc/DECISION.md) | Keep the representation result separate from prediction accuracy. |
| Second out-of-order core | [SoomRV reproduction](rsd/tc/cross/REPRODUCE.md) · [Loop controls](rsd/tc/second/loop/README.md) · [Layout](rsd/tc/cross/layout/README.md) · [Retention](rsd/tc/survival/README.md) | Matched bits and a routed slice do not settle the full clock cost. |
| Expensive branches | [Calendar audit](rsd/chains/scheduler/README.md) · [Perfect answers](rsd/chains/equal/README.md) · [Live selector](rsd/horizon/steering/README.md) | Check the timing model and distinguish hindsight from online selection. |
| Modern baselines | [Predictors](rsd/chains/BASELINES.md) · [Callback identity](rsd/chains/modern/README.md) · [Training records](rsd/chains/records/README.md) | Use correctly paired controls and account for storage outside the predictor. |
| Recovery | [Byte reuse](rsd/rejoin/fetch/README.md) · [Integer census](rsd/rejoin/audit/README.md) · [Paused operand test](rsd/rejoin/reuse/README.md) | Byte reuse missed its thresholds. Recurrence does not establish a useful value. |

## Offline checks

Run from the root of this branch with Python 3, assertions enabled and bash. No processor simulations are launched.

```sh
python3 -B results_new/verify_archive.py
bash research/rsd/chains/check.sh
bash research/rsd/rejoin/check.sh
python3 -B research/rsd/tc/admission/memory/trigger/verify_trigger.py
python3 -B research/rsd/tc/admission/memory/single/check.py
```

For wider checks and fresh build dependencies, see [RSD](rsd/README.md), [the second core](rsd/tc/second/core/README.md) and [the trace archive](rsd/chains/README.md). Input traces and external build trees have separate acquisition steps. See [CBP input provenance](rsd/chains/inputs/README.md) and [the CBP notice](rsd/cbp-time/NOTICE).

## Repository history

- [SGF and CVA6](https://github.com/devanshjoshi08/RISCV-Pipeline-Research/tree/sgf-evaluation-automation) includes the original pipeline studies, timing sweep and later controls.
- [Early RSD milestone](https://github.com/devanshjoshi08/RISCV-Pipeline-Research/tree/research/ooo-branch-memory) preserves the earlier out-of-order study.
- [Out-of-order evidence freeze](https://github.com/devanshjoshi08/RISCV-Pipeline-Research/tree/887f41b0eeac141b1262558f9eb568b5538a4f53/research/rsd) is the source for E1-E14 of the handoff. E15 uses the original pipeline tables. The current branch combines all three histories.

Archived file names and directories are retained for scripts, manifests and citations. Past verification scripts that check the entire historic checkout must run at their documented revision. Use the commands above for the combined tree.

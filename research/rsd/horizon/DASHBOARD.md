# Branch prediction and speculation dashboard

**20 December 2026 · Continue discovery · Hold manuscript**

[Experiment log](LOG.md) · [Reproduce](README.md) · [History study](../tc/DASHBOARD.md) · [68-program comparison](../tc/cross/results.html) · [Sensitivity results](sensitivity.csv)

**Best finding.** Choosing the most expensive branch mistakes can outperform fixing more mistakes. In the [equal-access experiment](cost/equal/README.md), each policy received perfect answers at 316,161 selected positions. Ranking by observed cost took **0.614% fewer simulated cycles** than ranking by miss count despite 494 more misses. Removing any one of six categories leaves 0.439–0.758% fewer cycles. The schedule uses hindsight and perfect directions. It demonstrates potential, with no practical speedup established.

**Counterevidence.** In the [72 live trials](steering/README.md), ranking by delay-weighted corrector wins lost **0.139%** to simple net wins and **1.331%** to unrestricted TAGE-SC-L. The selector needs extra metadata. [Earlier penalty-sensitive work](steering/PRIOR.md) already prioritizes expensive branches. Do not pursue a general cost selector as the contribution.

| Status | Evidence and decision |
|---|---|
| Closed | [History encoding](../tc/DASHBOARD.md) saved 0.04735% on six longer applications vs loop support, regressed 0.05272% on 45, and lost all [15 retention variants](../tc/survival/README.md). Preserve the proof and hardware archive. |
| Rejected | [Load comparison reuse](load/README.md), [selective data retention](recent/README.md) and [direct bypass](bypass/README.md) failed capacity, simpler-control or timing tests. |
| Rejected | [Recovery](recovery/README.md), [memory ordering](memory/README.md), [younger redirects](speculation/README.md), [targets](targets/README.md), [returns](returns/README.md), [predication](shadows/README.md) and [other screens](LOG.md) lacked usable coverage or breadth. |
| Rejected | [Allocation](overrides/README.md) saved 237 errors but cost 6,587 cycles. [Fast predictor repair](teacher/README.md) changed sign under write contention. |
| Active question | Can a processor identify **before issue** the costly misses for which operands can already be produced independently? The answer must improve measured time with real answers. |

**Next decision.** Test whether a short, independently executable producer chain is available early at *expensive* misses. Compare with established branch precomputation and ordinary issue priority. First require enough correct, timely answers in fresh workload regions. Avoid another score variant or large RTL investment until a source of those answers is demonstrated.

**Remaining blockers.** No independently validated mechanism, independent test set for this new direction, matched total hardware budget, or timing-closed implementation. CBP's correct-path model and perfect indirect prediction omit important interactions. The local SoomRV configuration lacks a dedicated indirect history predictor. The [corpus audit](corpus/README.md) identifies the workload gap. No journal draft has been started.

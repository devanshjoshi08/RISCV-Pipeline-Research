# Earlier load addresses as indirect target predictors

**Question.** A method dispatch might use an address previously observed at another dispatch site. Even on the first visit to a PC and target pair, can an earlier indirect transfer identify the right table and entry?

Run from the research directory after [frontend extraction](../frontend/SCREEN.md). CBP_SRC can point to the [CBP2025 checkout](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/ittage.h).

```
python3 -B indirect/pilot.py
python3 -B indirect/report.py
python3 -B indirect/source.py
python3 -B indirect/source.py --links
python3 -B indirect/check.py
```

The pilot uses the distributed 8-history-plus-base ITTAGE with static zero initialization, actual PCs in bytes, immediate correct-path training and a 500k warmup. Its own folded-history initialization only clears ghist[0] repeatedly. Static allocation avoids reading uninitialized history. Histories m0..m4 use the CBP treatment of unconditional control (including predicting returns), unconditional with returns only in history, all taken edges, all edges, and only indirect calls/jumps respectively. m5 is unbounded per-site last target. Primary m1 excludes returns from allocations and scoring. Results are dynamic target errors, no BTB availability, path timing or IPC model. [Seznec's original entry](https://jilp.org/jwac-2/program/cbp3_07_seznec.pdf), [recent bit-level predictor](https://arxiv.org/abs/2611.10913) and [interpreter lookahead](https://arxiv.org/abs/2609.34263) are relevant comparisons if this direction advances.

| Panel | Equal-trace m1 errors/ki | Pooled errors | Actual EA correct repairs | Harm to correct guesses | Repairs with age ≥64 | Online varying source net |
|---|---:|---:|---:|---:|---:|---:|
| LLBP server | 0.336 | 16,084 | 489 | 1 | 0 | 10 |
| SPEC26 | 0.053 | 966 | 758 | 763 | 0 | 22 |
| GTrace | 0.393 | 11,801 | 4,896 | 377 | 7 | 60 |

The address oracle uses the first load on the dispatch itself, otherwise the most recent load inherited through source registers, following a single producer chain. Last resolution at that address learns the target after a fixed 64-instruction delay. Inputs lack opcodes. This proxy can miss real sources or misattribute a load. For instance 14,955 server errors have no inferred load address. A sampled LLBP dispatch reads a register ID that preceding producers do not write. GTrace has just four errors without a candidate. Recent input data, even if traced, cannot ordinarily be used at fetch. Among GTrace errors 1,570 first PC/target pair occurrences have the right target already at the current address from a different site. Their existence says little about an achievable predictor.

The online experiment forbids current source addresses or actual labels at query. It learns offsets between this site's load address and those of the 12 preceding *resolved* indirect transfers, keyed by site, source PC and ordinal. It then predicts the target at the projected address from previous labels. The varying-address variant requires at least one change in source address with consistent learned offset. Controls include local history, target differences, prior dispatch transitions and exact address context. Per-PC agreement counters by base confidence choose each challenger independently. These are unlimited tables with cost-free lookups. In GTrace only 14 earlier-unseen PC/target pairs are repaired by raw varying projections, and five traces have net positive savings. Aggregate improvement of 60 errors is 0.002/ki. The PPM-like main predictor learns immediately while the side tables are delayed. A weaker delayed base could change the margins. No significant hardware justification emerged. The test leaves open better VM-specific or software-assisted predictors.

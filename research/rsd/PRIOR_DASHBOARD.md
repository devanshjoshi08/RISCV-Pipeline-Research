# RSD branch prediction dashboard

**20 December 2026 · Decision for IEEE Transactions on Computers · Manuscript on hold**

**Keep the single-branch experiment as a regression test. Stop developing the redirect filter as the lead contribution.** The strongest remaining question is when a chooser selects the wrong source of branch history and whether interference between branches explains it.

| Status | Evidence |
|---|---|
| Reproduced | [One corrected direction](e15/README.md) delayed learning by five or six calls on repeated sort. Restoring the wait bit brought execution back within 0.08% of baseline. |
| Weak generality | [432 memory-policy tests](e13/README.md) found one small filter win in 24 new comparisons. Across 11 programs, 38 of 528 related contrasts reversed a ranking. None cleared 1% on both sides. |
| Prior art | [XiangShan, gem5 and PHAST](literature/priority.md) already address suppression or timing of memory-predictor training. Priority for the specific ranking experiment remains open. |
| Stronger lead | [Matched training](e12/README.md) and [forced component tests](e17/README.md) exposed a chooser slowdown on ud and benefits on slre. Switching whole predictors has little room to help. |
| Completed | [Clean R0 to E11 replay](logs/replay-full.log) and 1,396 further simulations. [Archive check](audit/verified-output.txt) covers all 2,085 records. No experiments running. |
| Next | Measure which individual branches lose accuracy when sharing counters. Separate address collisions from delayed updates. |
| Unresolved | Per-branch cause, unseen inputs, realistic timing and second-core validation. No novel deployable predictor established. |

[Decision and next test](DECISION.md) · [Plan](PLAN.md) · [Experimental record](RESULTS.md) · [How to reproduce](README.md)

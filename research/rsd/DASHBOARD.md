# RSD branch prediction dashboard

**20 December 2026 · R0 and E1–E11 completed · Replay and E12–E15 active · Manuscript on hold**

| Question | Evidence and decision |
|---|---|
| What did we establish? | [A discarded store and load](audit/E7.md) trained persistent memory state on sort. [Matching the write time](RESULTS.md) turned a 96,106-cycle loss for shorter history into a 36,827–43,966-cycle win. |
| What failed? | The [selective filter](audit/e8.md) saved 12.28% on six-bit sort, yet PC-only won. Across five external programs, four layouts and three predictors, the filter won 3 times, tied 56 and lost once. Only sglib-combined changed. **Stop optimizing this filter.** |
| What is promising? | [Tagged prediction](audit/jump_analysis.txt) cut cycles by 18.10% on sglib-combined and 5.85% on huffbench relative to stock ten-bit gshare. It lost on average on three other kernels. Existing tagged prediction is a baseline. |
| What else failed? | [Better jump handling](audit/jump_analysis.txt) removed many decode flushes with little cycle gain. [Masking a discarded fetch slot](audit/lane_analysis.txt) saved 0.062% with stock jump handling. Use both as controls. |
| What blocks a claim? | Small inputs, idealized tagged timing, limited generality, no second core or independently reproduced novel predictor. The [literature review](literature/literature.md) shows close precedents. |
| What comes next? | Check [six additional images](holdout/README.md), stronger memory policies, matched training, a tournament baseline and a single-branch intervention. [Earlier hardware](literature/priority.md) already filters some squashed training. |

[Plan](PLAN.md) · [Experiment record](RESULTS.md) · [Reproduction](README.md) · [All layout results](audit/analysis.txt)

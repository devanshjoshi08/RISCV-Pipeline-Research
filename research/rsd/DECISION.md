# Decision record · RSD branch and memory prediction

**Keep the causal experiment. Retire the redirect filter as the lead performance proposal.** An out-of-order processor can discard a bad prediction's instructions while keeping a lesson from them. In RSD the lesson is a bit that makes a particular load wait for older stores. The bit can remain set until reset. The most valuable result here is how to distinguish this effect from a better branch predictor.

## Why the local result is credible

- **Rebuild.** The original pilot and fixed memory controls are byte-reproducible on the pinned revision. The [independent audit](audit/README.md) checks actual instructions and architectural outputs. [E7](audit/E7.md) identifies a specific branch recovery that discards both participants in the training event.
- **Change the direction once.** The [single-branch test](e15/README.md) changes the direction of one selected prediction on each of two separate runs. This delays learning by five and six sorting calls, saving 178,640 and 200,721 cycles. Reinstating the flag at its original retired count leaves differences of −1,246 and +3,746 cycles versus baseline. The clock edges differ slightly. This is evidence of a causal link in those executions, with no online way to pick those events established.
- **Change the memory state alone.** [Matching activation time](RESULTS.md) changes six-bit history from 96,106 cycles slower than ten-bit to 36,827–43,966 cycles faster. Even so, PC-only direction prediction completed the same work faster under *all nine* memory policies. A reversal between two choices may have no effect on the choice of the strongest predictor.

## Why the current proposal falls short

| Criterion | Decision evidence |
|---|---|
| Originality | [XiangShan, gem5 and PHAST](literature/priority.md) already address conflict eligibility, wrong-path learning or delayed training. We found no exact earlier report of this intervention and reversal in the targeted search. That leaves priority open. |
| Reproducibility | Local simulation reproduces the behavior. Independent audit code is available. No external group or second core has replicated the performance result. |
| Practical benefit | [E13](e13/README.md) crossed four direction predictors and nine memory policies. On six new programs, suppression saved 126 cycles on one configuration and changed nothing in the other 23. The same was true with store-specific waiting. No material reversal survived the predeclared two-sided 1% screen on any external program. |
| Evidence against a blanket negative | On ud, an extreme always-wait policy made tagged 6.53% slower than g10 after a 0.53% native advantage. On tarfind, matching store PCs saved about 11% across *all* branch predictors. Significant memory effects can exist without rewarding this particular branch-aware filter. |

The original five and six additional programs form two cohorts on one embedded suite. After seeing their results we treated them as exploratory. There is one bundled input per program, and only the original layout is crossed with every memory policy. Changed layouts are correlated sensitivity tests. Nothing here establishes a bound for server workloads or other cores.

## Alternative explanations

1. **Stale training and service capacity.** [E12](e12/README.md) matches one training event per edge, refreshes counters and preserves the tagged provider selected at fetch. The tagged advantage over fresh ten-bit gshare remained 4.35% on the first five and 4.02% on the next six. A second update event per edge had little effect on the original five. No measured queue overflow explains the result.
2. **Known predictor designs.** [E14](e14/README.md) and [E16](e16/README.md) add a 4,096-bit tournament baseline and four layouts. Tagged beat g10 by 4.19% overall and the tournament by only 0.65%. Removing one program can reverse the latter aggregate. The hybrid beat tagged on eight program means. With stock jump handling only slre cleared 1% against every comparator at every offset. These are comparisons of existing techniques with idealized access costs.
3. **Decode, wrong-lane history and layout.** [Jump and lane controls](RESULTS.md) show that improving one counter need not translate into similar cycle savings. Gshare, the hybrid and the tagged comparator also differ in indexing, replacement, training logic and table capacity. [Design precedents](literature/branch-alternatives.md) rule out a generic bias filter, a chooser or a recent-update bypass as adequate novelty claims.

## Research recommendation

**Study when sharing history causes an individual branch to be predicted worse, and whether that can be detected cheaply at prediction time.** The first experiment should distinguish harmful interference between branch addresses from bad choices between the PC-only and global banks. Keep memory scheduling as a controlled variable and the sort as a regression test.

The [fixed-bank experiment](e17/README.md) is the strongest reason to pursue that question. With jump handling separated and both banks still training, enabling the chooser cost 7.54% on ud relative to always using its global bank. It saved 14–18% on slre across four layouts against the same bank. Tagged used 1.07% fewer cycles than the hybrid in aggregate, and 1.05% fewer with memory clearing. The remaining differences are larger at the level of individual programs and sensitive to layout. On these executions, selecting either whole predictor once per program with hindsight saves just 0.18% over always using the better fixed model. That rules out a coarse selector as the next priority under the project's 1% screen.

### Next discriminating experiment

1. Record the competing predictions, selected direction and actual outcome by branch PC at retirement. Record counter index, previous writer PC, write age, training order, replacement and recovery. Preserve independent reference checks. First inspect ud and slre, then report every program. Neither branch-level harm nor an online signal has been established.
2. Compare normal training with a diagnostic table keyed by full PC and history to remove cross-PC collisions. Isolate the effect of training traffic by suppressing selected writes but preserving their service slots, then removing the same requests before arbitration. Keep the selector and PC bank updates constant. Match metadata, ports and deadlines in any implementable follow-up. Test both memory-state policies.
3. If removing collisions erases the effect, ordinary aliasing is the explanation. If the remaining harm follows unchanged PCs across layouts and inputs, test an online way to recognize those branches against conventional tournament, bias filtering, YAGS and a realistic tagged predictor. Match clock cost as well as storage. Discard the proposal if the benefit comes only from an oracle, known baseline, one binary or one memory policy.

This is a direction for further research. All current workloads have been examined. A positive contribution requires new inputs, larger applications, an independent out-of-order model, physical cost evidence, an updated prior-art review and external validation. The manuscript remains on hold.

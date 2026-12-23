# Does the choice of correction change the usefulness of already computed logits?

11:19 UTC. After a joint proposal vector X is rejected, the verifier has often already computed target logits for the next row *assuming X*. With the repaired vector Y committed, those logits no longer define the valid target law. However, they can define a **fresh proposal** sampled independently next round and verified against the new target. Do not reuse any already-observed future random draws. [Carryover Drafting](https://arxiv.org/abs/2609.14717), [ReTrace](https://arxiv.org/abs/2608.29748) and [target probability reuse](https://arxiv.org/abs/2610.29210) motivate comparison. The new question is whether choosing a correction coupling that preserves more codebook IDs makes existing logits substantially better proposals on the corrected prefix.

On the archived 32 independent FP32 unconditional trajectories, select rows 8 through 38, avoiding the delayed padding. Evaluate one-step maximal coupling with W6 proposal Q first, no lookahead selection. For each actual committed output Y sampled under P, the conditional probability of a mismatch is d(Y) = [1−Q(Y)/P(Y)]₊. When positive, draw an erroneous draft X from the reverse mismatch kernel. One control independently draws from [Q−P]₊, the other uses a balanced tree of bounded maximal couplings with P and Q exchanged. Exchanging sides defines a valid forward coupling even without proving equality of the actual forward implementation, and the two-state induced coupling is symmetric under swapping sides. Neither changes the marginal forward Q or committed P. Weight by d(Y). Compare the two incorrect contexts using the same network and prefix. Recompute unperturbed contexts to check every emitted logit against the teacher-forced archive.

Estimate the true joint acceptance of a fresh draft from the old next-row logits using the Bhattacharyya proposal proportional to square root of the product of probabilities, independently per head, and exact normalizing constants. Also compute independent per-head acceptance and the coefficient upper bound. Compare to using the unaltered current distribution to predict the next row. A conditional one-step agreement benefit is not an end-to-end speed claim. Check a second proposal model and truncated support if meaningful. Later mismatches selected after a prior block's rejection are a different distribution.

## Measurement

`sh cohort/repair.sh` from the research root replays all six reverse tests into scratch and compares each to the stored observation. See [summaries](repair.txt) and [analysis](repair.py). On full support the 6-bit pilot estimates 18.76% marginal rejections. On the mismatch subset, the mean changed head count is 7.83 for independent residual vectors vs 2.93 for the tree. Corresponding next-row acceptance rises from 17.02% to 40.53%. The paired 95% percentile interval for the difference, resampling 32 trajectories, is 22.07–25.18 percentage points. A second conditional sampling seed yields 16.51% vs 41.24%. Reusing the 32 histories across defenses is a sensitivity test. All 32 trajectories have a positive effect at each setting below.

| Weight precision | Support | Rejection probability | Next overlap, independent | Next overlap, tree |
|---|---|---:|---:|---:|
| 4 | full | 72.99% | 15.58% | 36.84% |
| 6 | full | 18.76% | 17.02% | 40.53% |
| 8 | full | 4.55% | 16.27% | 43.03% |
| 6 | top 50 | 21.92% | 6.07% | 33.29% |
| 8 | top 50 | 5.99% | 6.34% | 37.45% |

The independently drawn [forward check](../audit/forward/RESULTS.md) observes 174/992 rejections and 16.75% vs 43.25% conditional agreement, consistent with the magnitude of the reverse result. Any proposal based on the old prefix still has to pay for verifying the corrected one. Reuse is especially questionable when the drafter must catch up regardless. The [no-extra-drafter tests](../sweeps/PLAN.md) therefore evaluate repeated correction directly.

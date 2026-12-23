# Recovering hidden proposal mixtures

23 December, 11:40 UTC. See [exact suffix protocol](checkpoint.md). Initial screens indicate that the benefit is too small or expensive under tested controls.

## Immediate predecessor posterior

At a cut with actual emitted y, the preceding old token u has posterior d=(q−p)₊/TV(q,p) under independent positive-residual partners. Indeed its mismatch measure [q(u)−zp(u)]₊ times first-coin probability gives [q(u)−p(u)]₊. The second coin depends only on y. If y is retained instead, that posterior is

    α δ_y + (1−α) d,
    α = ([q(y)−zp(y)]₊−[q(y)−p(y)]₊) / ((1−z)p(y)).

Only positive-probability events are considered. Arbitrary maximal couplings use the corresponding reverse mismatch law conditional on y instead of d. At now-retained row i, reveal the old path through i−2 and old proposal labels through i−1. Partition the preceding old token by a predetermined top-B set from its old q and singleton cells for the rest. Condition this posterior on the cell containing u, then mix cached target child rows inside it. This is the new proposal label. It determines the correct conditional law given that information because row i after backward retention has old target law conditional on old u. Earlier new proposal labels use a subset of that information and prior retained tokens. The construction can thus repeat across waves. It requires exact stale child logits, with no additional conditioning on future active rows. As before, visible histories hide these latent details.

At the first retained row, one could instead draw m−1 additional conditional reverse partners after seeing the correction. The actual old token and these partners are exchangeable, so conditioning on their multiset permits the empirical average proposal across the m target child rows. This is feasible mathematically. Paying for m−1 counterfactual target evaluations at this stage is usually dominated by scoring the actual corrected prefix. An independent batch with the same old shared prefix and identical residual posterior could use these rows without replacement. Distinct output requests require a proof of joint independence, and the necessary sharing was absent in the measured trajectories.

## Controlled comparisons

Run from this directory with Python 3.10+ assertions enabled.

```sh
python3 sibling.py > sibling.txt
python3 sibling_sweep.py > sibling.csv
python3 tree.py > tree.csv
sh real.sh
python3 real_score.py real.csv > real.txt
```

[Simple cases](sibling.txt) recover all binary shift loss from 23/8 down to two calls with four extra active sibling rows. [Random panel](sibling.csv) costs count only active mixture taps. Some models regress in total calls even where one row's marginal acceptance improves. Real precomputation costs are larger. [Tree comparator](tree.csv) pays every top-B sibling row on every interior proposal parent in addition to path nodes and, on correction to an evaluated sibling, emits an independent target bonus from the child row while dropping one retained position. The mixture uses precisely the same tree. On random panels relative call savings against this tree span 0–0.41%. Some individual cases regress. The adversarial binary softened shift L=6 still gives 2.746→2.000 calls with a two-child tree. These comparisons count passes and tree nodes, excluding any hardware scheduling effects.

## Real model diagnostic

[Raw](real.csv), [summary](real.txt). Use the same 32 unconditional MusicGen trajectories and exact FP32 verification checks as the [parent's correction experiment](../../cohort/REPAIR.md). At positions 8,13,…,38 take the observed target vector y. Weight by probability of disagreement given y against W6, totaling 0.18330 per selected row. For the 132 nonzero cases sample eight independent reverse partners under global positive-residual or balanced product coupling. Evaluate each stale next target row at the real old prefix and alternative predecessor. For each sample count m, estimate overlap between the true next row and uniform joint mixture of the first m stale rows via 8192 independent draws from the true next row, averaging min(1,qmix/p). The control averages individual components' overlap using the same draws. Bootstrap resamples trajectories 3000 times. These data reuse project helpers for reverse partners and model evaluation, so they do not independently validate that implementation.

Weighted acceptance for the balanced pair moves from 39.77% to 44.57%, and eight samples move 40.23% to 50.95% (paired increase 10.18–11.27 percentage points in a trajectory percentile interval). Global residual partners reach only 25.17% even at eight alternatives. A new proposal from independently averaged head laws attains 51.74% for balanced samples, requiring new draws. A fresh W6 row evaluated on corrected context reaches 81.8%. A mixture of product distributions has no direct factorization into the existing product verifier. These gains assume access to alternate rows, measure only first retained row after a one-step correction and imply no speedup.

## Prior and scope

[Block Verification for Speculative Coupled Decoding](https://openreview.net/forum?id=cLL6ddjWCC) makes corrected suffix reuse an especially close precedent. The [team review](../../literature/carry/README.md) identifies limitations of the public details. [Multi-Future Drafting](https://arxiv.org/abs/2611.13017) uses learned modes and a mixture-ranked tree. [ReTrace](https://arxiv.org/abs/2608.29748) and [Carryover Drafting](https://arxiv.org/abs/2609.14717) reuse rejected representations in trained drafters. [Target probability reuse](https://arxiv.org/abs/2610.29210) motivates the exact-context tree comparator. Direct priority for the immediate-sibling posterior remains unestablished. Existing evidence does not justify deeper implementation.

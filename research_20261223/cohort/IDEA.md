# Simultaneous agreement for independent speculative requests

First formulation 2026-12-23, 11:00 UTC. Proposed result for independent categorical requests at a single depth. Seek prior overlap in simultaneous maximal couplings, product-measure total variation, monotone transport, hierarchical matching and speculative decoding. This is mathematical evidence, with the systems case still to earn.

## Proposed theorem

Group the requests into any fixed rooted binary tree with one request per leaf. At a leaf i, a proposed token Xᵢ has law Qᵢ. A fresh target token must have law Pᵢ. Inputs and outputs each need their product law. Write Q and P with subscript S for the corresponding products in a subtree. There is a randomized map of independent drafts to independent targets which, **simultaneously at every node S**, attains

    Pr[Y_S = X_S] = sum_x min(Q_S(x), P_S(x)).

No coupling can exceed this because every diagonal entry is bounded by its two marginal masses. This optimizes total expected accepted proposals and also the probability of not needing recovery for each prescribed nested group. No claim is made for arbitrary crossing groups, for independent acceptance flags, or for the same sample as a given per-request random seed. The tree may depend on external state and the distributions. Selecting the tree based on the sampled X requires a separate argument.

## A forward sampler

Compute r_i = P_i(x_i)/Q_i(x_i) at the sampled tokens (positive denominators), and multiply within each subtree. Accept all with probability min(1,r_root). Upon failure the current subtree has r<1 and must produce a replacement with ratio s>1, allowing infinity when its Q mass is zero.

* At a leaf draw from normalized positive part of P−Q.
* When only child A has r_A<1, replace it recursively. Keep B. Symmetric for B.
* When a=r_A<1 and b=r_B<1, draw two recursive replacements independently. Write their ratios as u=s_A>1 and v=s_B>1. Replace only A with probability α, only B with β, and both with the remainder.

    α = (1−a) max(0,b u−1) / ((1−a b)(u−1))
    β = (1−b) max(0,a v−1) / ((1−a b)(v−1))

Interpret max(0,b u−1)/(u−1) as b when u is infinite, and similarly for v. The two probabilities sum to at most one since the corresponding two quotients are bounded by b and a, and (1−a)b+(1−b)a ≤ 1−ab. Only a strict positive direction is ever chosen. A leaf with a zero target at its drafted token can never remain unchanged.

A balanced tree allows O(B) scalar operations for B requests after gathering likelihoods and at most one positive-residual categorical sample per surplus proposal leaf. An upward pass suffices to compute draft ratios. A forward visit requires no reverse samples. A parallel residual implementation can sample at every leaf with r<1 and build one choice and the resulting output likelihood ratio per node bottom up. Then propagate selection bits top down. This avoids copying tuples at every level. Complexity excludes any vocabulary scan, synchronization, storing token state, and the numerical costs of products. Plenty of plausible cases lack any speed benefit.

## Proof by binary composition

For a group with source q and target p, call a state x a source if q(x)>p(x), a sink if p(x)>q(x), and neutral if equal. A maximal coupling keeps min(q(x),p(x)) on each diagonal. Its off-diagonal flow F(i,j) has rows q(i)−p(i) on sources and columns p(j)−q(j) on sinks. Each internal subtree is assumed to have such a coupling that attains all its own descendants' maxima.

Decompose each child into two-state pieces, one for every edge i→j of positive flow f. Put the following unnormalized masses in its two columns.

| | source i | sink j |
|---|---:|---:|
| q piece | f q(i)/(q(i)−p(i)) | f q(j)/(p(j)−q(j)) |
| p piece | f p(i)/(q(i)−p(i)) | f p(j)/(p(j)−q(j)) |

Both rows have identical total. Each column retains its original ratio. A neutral state has a singleton piece of its common mass. Summing pieces recovers both rows of the original laws. The maximal two-state transport of each piece is unique and recovers precisely the original edge f and its share of the diagonals.

Take each Cartesian product of a left and right piece, independently. Within its 2×2 square, q is stochastically below p in coordinate order (source 0, sink 1). Place all available matching mass on the diagonal for each of the four tuple states. Residual 00 is a source and 11 is a sink, ignoring zero-total states. Each mixed state 01 or 10 that is a sink draws its deficit from 00. Each that is a source sends its excess to 11. Send the remaining excess from 00 to 11. Feasibility follows from stochastic order of the lower set consisting of 00 and the mixed sinks, or directly from the two probability bounds above. Neutral and zero cells send no flow. With a singleton on one side simply use the other side's two-state transport.

This transport only moves upward in either coordinate. Each projected child transport is therefore its unique monotone two-state coupling multiplied by the other piece's mass. After summation the full child coupling is unchanged, including every descendant agreement. Each square matches all its diagonal mass, and signs of q−p for the same tuple never differ across its pieces because the column ratios are fixed. The parent coupling is therefore maximal. Induction proves the claim, with the familiar maximal leaf coupling as base.

To obtain the conditional algorithm, condition on input tuple x and its residual (off-diagonal) event. Piece weights given x are unchanged by this event since the residual fraction max(0,1−r(x)) is constant across pieces. Child pieces therefore remain conditionally independent. Given a source child state, its paired sink is drawn with probability f/(q(i)−p(i)), which is exactly a recursive replacement. In a mixed source, only its source child moves. In a 00 source, divide the deficit of 10 by the excess of 00 to get α using q(1)/q(0)=(1−a)/(u−1) in the left piece. Similarly the 01 deficit yields β. No sampling of a paired source for an unchanged sink is needed. The mass formulas cover zero-probability endpoints directly, including the indicated limiting conventions.

## Scope and failure tests

Joint verification within one batch row can be iterated over time if future randomness conditional on the *complete exposed state* is fresh, both laws factor across active requests and every surviving speculative draft is still generated from its prescribed conditional. Commit only valid accepted prefixes and required replacements. A decision at step t must not inspect future draft tokens that are assumed independent at t+1. Emitting a standard target bonus for each accepted request can make total expected progress identical to ordinary sampling. Compare against individual maximal verification with ragged progress, synchronous verification with simple joint acceptance and joint rejection resampling, grouping by estimated overlap, independent fallbacks, and continuous batching. The target model may change numerically under a different batch shape. Acceptance flags need not be independent, user-visible checkpoint determinism can be lost, and timing/privacy concerns require separate design when batching separate users. Focus on trusted same-job parallel samples and finite systems work. No deployment claim.

## Prior art update, 11:04 UTC

**Withdraw any claim to the existence result.** [Sharpe's September 2024 exchange lemma](https://masharpe.wordpress.com/2024/09/23/general-lemma-for-simultaneously-maximal-coupling/), [October algorithm](https://masharpe.wordpress.com/2024/10/08/full-pseudocode-for-sampling-from-a-simultaneous-maximal-coupling-of-bayesian-networks/) and [rough draft](https://masharpe.wordpress.com/wp-content/uploads/2024/10/mrc_ref_rough_draft_2024_10_15.pdf) already cover tree products. Independent verification finds our sampler collapses the previous algorithm's self loops. At a forced change, sample the two independent child-change bits conditioned on at least one. If both, change both. If only A initially, draw its changed y and leave B fixed with probability max(0,1−1/(ub))/(1−1/u), otherwise also change B. The probability of the A-only path equals α by multiplication and the symmetric path gives β. For b=0 the initial A-only path has zero mass. This serial variant needs exactly one positive-residual sample per changed leaf, with worst-case O(B) depth. The eager balanced parallel version takes O(log B) arithmetic depth at risk of unused surplus draws. Distinguish bounded simplification from new law.

The [independent exact checker](../audit/product_check.py) found 5,515 small test problems consistent with the lemma and an explicit distributional failure if the tree depends on the realized proposals. On the [real model panel](../frontier/coupling/aggregate.csv), SmolLM2-135M drafting for the 360M model, T=1 mixed, agreement for all eight requests rose from 17.19% to 30.50%. Synchronizing still loses to asynchronous progress and a classic rejection sampler over the joint space can match the joint probability. No end-to-end claim. Main followup is [block verification without a joint normalizer](BLOCK.md).

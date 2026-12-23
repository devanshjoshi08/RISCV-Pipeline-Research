# What a first batch of sparse confidence probes can certify

23 Dec 2026. Static independent check of [full.py](../interactions/perm/full.py) and [guard.py](../interactions/perm/guard.py). [Pilot observations](../interactions/perm/guard-notes.md) belong to interactions. No timing runs here.

## Conditional law

[TLC Algorithm 2](https://arxiv.org/pdf/2604.09921#page=17) first samples one independent candidate token per position at temperature A. Its confidence uses the original untempered softmax probability. Given these proposed tokens Yᵢ, let wᵢ=pᵢ(Yᵢ)^(1/B), for position temperature B>0. Taking the K smallest independent exponential keys Eᵢ/wᵢ generates the sequential probability-proportional-to-weight law without replacement. This is [Gumbel top K](https://arxiv.org/pdf/1903.06059#page=3). [Who Gets Unmasked, Appendix B](https://arxiv.org/pdf/2610.24795#page=13) specifically uses this construction for TLC. It is not uniform over subsets.

For R≥K, inspect the R smallest raw keys Eᵢ, independently of all Y. If the Kth adjusted key in that prefix is smaller than raw key R+1, every outside key loses, since wᵢ≤1. Otherwise retain the same random tape and evaluate the dense decision. This preserves the sample **pathwise** for each fixed proposal table and keys. Conditional on prior commits, a new tape restores the same argument for the next state. For K>1 all K commitments must use the original state and proposed tokens, with no intermediate denoising call. Reusing stale marks after a changed state would need separate justification.

The MLX pilot uses A=.8, B=1 and K=1. Prefix and fallback index randomness by absolute reveal step and position. Hidden activations in the guard cache correspond to the prestate of the first failed certificate. Rounding the weight to [1,2²⁴] and dividing by this integer simply changes the key scale relative to the dense arm. The pathwise claim requires exactly matching projected logits, marks, arithmetic and tie order across batch widths, and an inactive sentinel above all active priorities. Compare certified rows directly across widths and keep equality triggering dense fallback. Real-law exactness does not follow from the measured path matches under finite arithmetic.

## Bounds for planning

Let there be m active positions and R<m. Conditional on the unordered set H of the first R labels and next key τ, those R keys are iid Exp(1) truncated at τ. Integrating the independent token marks, each inspected label succeeds independently with probability

    aᵢ(τ) = E[(1 − exp(−τwᵢ))/(1 − exp(−τ))] ≥ E wᵢ
    E wᵢ = Σᵥ pᵢ(v)^(1/A + 1/B) / Σᵥ pᵢ(v)^(1/A).

For K=1 the probability of dense fallback is at most (1−μ)^R, where μ averages these means over m. Indeed, the mean of products ∏(1−E wᵢ) over uniform H is at most that power by Maclaurin's inequality. For arbitrary K, Markov's inequality on λ raised to the count below τ gives the upper bound λ^(1−K)(1−μ + λμ)^R for 0<λ≤1. A small position temperature can make μ tiny. A hard top-K policy at B=0 requires a different certificate.

## No uniform improvement at a fixed cap

**Claim.** Under the opaque row model below, no exact competitor can increase the probability of finishing in ≤R distinct row reads on some inputs while weakly increasing it on every input. This includes sequential adaptive competitors, distinct from optimizing a single input, an average across workloads, or a timing objective.

1. Each row parameter θᵢ varies independently. A row read exposes it. The algorithm has no additional correlated information. An exact result consists of K positions and their tokens. Assume an emitted row is queried. As interactions observed, this follows automatically for arbitrary finite logits and at least two tokens. Emitting token v at i without reading i has probability independent of θᵢ and bounded above by its proposal probability, whose infimum is zero.
2. Allow a deterministic anchor for each row producing confidence one. Fix an output o with position set O and consider joint probability of o and stopping by R. In any algorithm this mass is a sum over touched sets H⊇O, |H|≤R, of functions of θ_H alone. A mixed difference replacing any R−K+1 off-O coordinates by anchors vanishes, since every term omits at least one of those coordinates.
3. The exponential certificate achieves the *entire* output mass for o when at most R−K positions outside O are non-anchors. On outcome o, any outside raw key preceding the Kth adjusted winner must be a non-anchor. Almost surely all K winners and all such competitors fit within R.
4. Suppose another exact policy weakly dominates the total probability of finishing by R. Induct on the number of non-anchor rows. If more than R−K outside O are non-anchors, the mixed difference in step 2 forces agreement on o by agreement at all lower counts. Every other outcome already saturates its exact mass by step 3. Aggregate dominance therefore forces equality on these outcomes too, including the all-anchor base. This proves the claim.
5. For finite logits approximating a one-hot anchor, first fix the input and its finite grid of 2^m settings in which each row is original or near-anchor. Take a common convergent subsequence of the competitors' bounded joint masses. Exact outcome laws and certificate probabilities converge to their anchored limits by finite marks and almost-sure absence of ties. The same vanishing mixed differences hold in the limit. The original setting is unchanged throughout. Competitor continuity is unnecessary.

This is an oracle result. A known projection matrix, accessible hidden states, partial vocabulary probes and a trained prior can break the independent opaque-row assumption. The statement does not imply that the measured width is optimal.

## Collision check

[A* sampling](https://arxiv.org/pdf/1411.0030) gives general upper-envelope pruning. [Zhang, §6.3](https://arxiv.org/pdf/2612.22215#page=26) explicitly compares Eᵢ/Uᵢ against best revealed arrival for one draw and uses mixed differences for full-read necessity. Its main oracle target is independent samples with replacement. Conditional on fixed weights, the minimal prefix touched here has the same distribution as the distinct probes of cached rejection sampling ignoring already accepted positions. For any set D, avoiding D until the Kth winner requires no raw D arrival before the Kth adjusted arrival outside D. This probability is identical for independent Poisson proposal lanes thinned by wᵢ. Avoidance on all subsets determines the touched-set law. This identity is for minimal distinct probes and does not account for the padding and extra reads from a fixed-width GPU schedule.

[Filtered Gumbel Sampling](https://arxiv.org/pdf/2612.26706#page=1) already executes a bounded GPU search then a dense fallback to save double logs at vocabulary items. [FEROM, Appendix C](https://arxiv.org/pdf/2611.10369#page=17) analyzes hard confidence ranking. [DynaTE](https://arxiv.org/pdf/2610.11284#page=12) pipelines LM-head outputs with sampling. The potential distinction is skipping whole stochastic position projections in confidence-based denoising. Neither general priority-based sampling nor the K=1 upper-bound rule is new. The no-uniform-improvement proof uses familiar ingredients and alone is weak publication evidence.

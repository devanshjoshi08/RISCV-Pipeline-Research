# Exact first-round frontier at a homogeneous anchor

Pre-register the candidate and comparator for the sparse confidence problem. There are m opaque rows. A row supplies a latent token and its weight in (0,1]. Given the rows, the exact target is the ordered K-tuple of distinct positions drawn sequentially with probabilities proportional to remaining weights, and their payloads. A start-stage query may read at most R rows, where 1≤K≤R≤m. It can finish immediately or pay for more queries and finish exactly. Optimize the chance of finishing with at most R readings. Grant adaptive queries within this budget to competitors. Assume no informative side data on unread rows.

Fix a constant a in (0,1]. Define for 0≤k≤m−R

    P_k = C(m−k,R) / C(m,R)
    L_k = product over j=0..K−1 of (m−k−j) a / ((m−k−j) a + k)
    β = min_k L_k / P_k .

This includes k=0 so β≤1. For the homogeneous weight profile w_i=a, **β is the exact maximum probability of finishing in R reads** over all universally correct policies in this model.

Proof of upper bound. Sample a uniform k-subset of rows independent of execution and change their weights to 1. Every successful all-a execution reads a set of at most R distinct rows, hence misses every changed row with probability at least P_k. Conditional on that miss its transcript is unchanged. It emits only unchanged rows because every emitted row must have been read. The target total probability of emitting only unchanged rows is L_k, establishing the bound. The argument assumes exactness over all possible row lists and requires neither exchangeable scheduling nor a fixed number of queries.

Construction. Uniformly sample R distinct labels and retrieve their marks. If any queried weight exceeds a, defer. Otherwise sample K of the R labels in random order, and emit this tuple with probability β times the product over its weights of w_i/a. All these operations can be performed over R labels. For example, Floyd's uniform subset method followed by a partial shuffle requires no scan over m.

For correctness, condition on the full mark list, even though the algorithm does not expose it. Write k for the number of weights exceeding a. For a fixed ordered tuple O of K distinct low labels, its unconditional early-output probability is

    G(O) = β * [C(m−k−K,R−K)/C(m−K,R−K)] * product(w_i/a) / (m falling K).

A tuple including a high label has early mass zero. If m−k<R take G=0. At step j of a low tuple, remaining weight is at most (m−k−j) a + k. Multiplying the resulting conditional lower bounds gives the exact target mass F(O)≥G(O), by β≤L_k/P_k. On deferral reveal the unobserved marks and sample proportional to F−G. A direct implementation samples from F, rejecting with probability G/F. Its conditional cost can be high on rare misses, but the unconditional extra number of trials averaged over immediate acceptance is at most one. For K=1 the residual has just a low and a high piece proportional to weights and can be sampled directly. On the all-a input the first-stage success probability exactly equals β.

As m→∞, R→∞, R/m→0, K fixed and aR→0, the minimizing k is of order m K/R. The approximate success is (e a R / K)^K. A pathwise ordered exponential certificate approaches (aR)^K/K! to first order in that regime. This approximation is for intuition, separately check finite m calculations. No claim of universal domination. For K=1 at a≥(m−R)/(R(m−1)) and R<m the bound β=1 follows from P_{k+1}/P_k=(m−k−R)/(m−k) and the decreasing ratio of consecutive maxima of the reciprocal objective. A homogeneous amplitude interval is an optimizing profile, not a distributional workload assertion.

An opaque confidence row with uniform token law over d supported tokens gives conditional amplitude a=d^(−1/Tpos), irrespective of the token temperature. A one-hot row supplies amplitude 1. These give concrete latent examples and versions of the converse for algorithms exact on full stochastic output laws. If the token supports are wholly unknown with arbitrary finite logits and at least two tokens, emitting token v from an unqueried row i has probability bounded by the chance of sampling v at i, which can be made arbitrarily small while preserving all observations. This forces reading each emitted row. With finite numerical conventions and support floors this reasoning needs separate checks.

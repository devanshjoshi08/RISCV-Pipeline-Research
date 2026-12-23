# Fixed-budget thinning with heterogeneous weights

## Binary profiles, K=1

[Anchor proof](ANCHOR.md). [Closed forms](closed.txt), [exact checks](exact.txt). Enumerating 1,008 cases with m≤7, K≤3 gives 38,960 ordered output events matching after residual correction. A fresh unconditional fallback changes the law on 276 cases, maximum TV 0.25. The homogeneous m128 R16 K1 examples give 100% early completion vs the path-preserving exponential race's 66.88% at a=1/16, and 84.52% vs 41.97% at a=1/32. Exp succeeds iff its Kth raw order statistic divided by a falls below the (R+1)st raw arrival. The gap between these order statistics is a sum of independent exponential variables at rates m−K through m−R, independent of the Kth time. [closed.py](closed.py) evaluates its Laplace transform against the binomial survival expansion.

For exactly two weights a,1, k of m high, let H_{ks} be the hypergeometric probability of seeing s high labels in R. Variables l_s,h_s are probabilities of selecting a uniform observed low or high member at that count. Require l_s+h_s≤1, l_R=h_0=0, and for each k

    (H l)_k ≤ (m−k) a / W_k
    (H h)_k ≤ k / W_k
    W_k=(m−k) a+k.

These are necessary and sufficient for symmetric exact completion by residual. They optimize any exchangeable binary prior by linear programming because random permutation of labels before a policy preserves its prior objective. Any successful adaptive path can be padded to R distinct reads and the random order of the observed colors conditional on s is independent of k. The output position within each observed color can be made uniform. [binary.py](binary.py) includes a simple closed variant l_0=β, h_{s>0}=min_k [k/W_k]/[1−H_{k0}] for k>0. The [numerical solve](binary.txt) reports constraint violations and should be treated as a diagnostic. For m128 R16 a=1/16 with a 1% prior high rate, the exponential method gives 71.8%, β alone 85.1%, the simple variant 96.5% and the optimized upper 99.89%. Extending these policies to arbitrary w by treating w≤a as low and thinning by w/a, and high by w, suffers from loose within-class caps on real inputs.

## Continuous envelope, K=1

Use a single a in (0,1). Independently mark each queried i high with probability q_i=max(0,(w_i−a)/(1−a)). Otherwise the row is low with weight min(w_i,a). Given s marked high among R, spend probability f_H(s−1) on each high, and min(w_i,a) f_L(s) on each low. The remaining mass triggers a dense residual evaluation. The success path reads exactly R positions, no scan of m. Require both sequences length R, decreasing, discrete convex and nonnegative. Impose

    s f_H(s−1) + (R−s) a f_L(s) ≤ 1.

Terms with zero coefficients are skipped. Conditional on all weights and inclusion of i, let X be the count of independently marked highs in a uniform subset of R−1 other positions. Before seeing any marks, the mass spent at i is exactly

    G_i = R/m · E[(w_i−q_i) f_L(X) + q_i f_H(X)].

On fallback sample proportional to w_i/W−G_i. One direct implementation computes the distribution of all other high counts by polynomial products, then averages hypergeometric reads conditional on each total. Sampling from the original law on deferral is biased. Dynamic programming, numerical stability and recovery overhead matter in any throughput proposal. We only test work.

For either convex f, E f(X) is at most its value when all other q_j equal their mean u. Equalizing two values with fixed sum leaves contributions where neither or one is drawn unchanged in aggregate. When both are sampled, the increased product of the pair multiplies a nonnegative second difference of f. Repeated pair averaging converges to the equal vector. Then X has law Binomial(R−1,u) and W≤w_i+(m−1)(a+(1−a)u).

Let B(v,f) = R/m · [v+(m−1)(a+(1−a)u)] E_binomial f(X). The three univariate inequalities

    B(a,f_L) ≤ 1
    B(1,f_H) ≤ 1
    [a B(1,f_L)+B(a,f_H)]/(1+a) ≤ 1

suffice for G_i W≤w_i. For w_i≤a the first applies directly. For w_i≥a these are the normalized degree-two Bernstein coefficient inequalities in q_i. For each inequality, enforce all degree-128 Bernstein coefficients in u. The degree-R coefficients before elevation follow by product with a linear function. Elevation to degree D is averaging the old degree-R coefficients using hypergeometric weights from a population D. This gives a linear program in 2R unknowns. [smooth.py](smooth.py) rounds the solver solution to integer coefficients, restores monotonicity and convexity, scales conservatively and checks each final inequality over exact rationals. It does not claim optimality of these sufficient conditions.

## Results and reproduction

[Fixed states](onreal.txt), [continuous](smooth.txt), [block comparison](schedule.txt), [service cost](cost.txt). Run from the directory containing this file.

```sh
python3 exact.py > exact.txt
python3 closed.py > closed.txt
sh lp.sh binary.py > binary.txt
sh ../runner.sh measure.py > real.txt
sh lp.sh onreal.py > onreal.txt
sh lp.sh smooth.py > smooth.txt
sh ../runner.sh block_probe.py > block.txt
sh lp.sh block.py > schedule.txt
sh lp.sh dispatch.py > cost.txt
```

The first three fixed texts train each policy and the last three evaluate it. The contexts share vocabulary, model and synthetic construction. Masked-state tests on T128 draw 64 independent latent token arrays per text at each mask count. The 127-mask case is the same BOS-only state across texts. With 96 masks, R8, Tpos=1, direct exponential succeeds 76.3%, the binary cap 39.9% and continuous interpolation 80.4%. At R16 direct reaches 94.8% vs 92.8%. The apparent 24.0%→37.1% at BOS-only, R16, occurs at just one event per full trajectory.

[TLC §4.1](https://arxiv.org/html/2604.09921v1) uses 32-position blocks. A related MDLM test uses a 128-token prefix, 128 masks, and the first 32 active positions in one block. At K=1,2,4 generate one trajectory per text and K with Ttok=.8 and Tpos=1, and keep 32 latent confidence vectors per state. K=1 fixed R4 continuous reduces ideal projected rows over the block from 384.5 to 356.3, with R8 from 362.1 to 355.0. The cost proxy charges one per queried row and α extra per additional interaction, ignores duplicate work, and excludes the common backbone and arithmetic for posterior probabilities. Width chosen by training means independently at every m. Tuned one-shot E gives 336.4 at α=0 and adding LP among R4,8,16 gives 330.7. Repeating E until certified lowers that to 207.2, or 351.6 at α=4. Adding LP does not change either choice. At α=16 trained direct strategies and LP both give 439.3. At larger K direct E has less headroom. A test total over dense can occur because tuning uses other passages.

The homogeneous optimization result remains a theoretical candidate. [Interval sampling](https://arxiv.org/pdf/2612.22215) covers the closely related expected-access formulation, lower bounds and compensation. No exhaustive priority claim. No robust evidence that this extension improves architecture-level performance.

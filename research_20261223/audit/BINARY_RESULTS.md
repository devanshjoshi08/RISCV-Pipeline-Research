# Binary rejection feasibility in closed form

Use successive proposals without replacement from fixed q, fixed independent rejection uniforms in [0,1), unnormalized target weights e, and the strict acceptance convention in REJECT_PROTOCOL.md. Both proposed tokens have positive draft weight. There is at least one unobserved token whose target weight is unconstrained and nonnegative. Additional target observations are fixed at this parent only. A candidate may be possible for one completion but impossible for another. Impose no artificial proportional restriction on the actual unknown target.

Write S for observed target mass, W for hidden draft mass, Q₀ for total draft mass, Q₁=Q₀−q₀. To allow the first rejection, total target mass must be at least Q₀e₀/(u₀q₀), so define L=max(S/Q₀,e₀/(u₀q₀)). The first child is feasible iff e₀Q₀>u₀q₀S. If u₀=0 and e₀>0 the first child must be accepted, and if e₀=0 discard the second argument in L. At this minimum feasible total, unobserved target mass is z=Q₀L−S. The lowest hidden positive residual is (z−WL)₊. It is attained by putting the hidden total in proportion to hidden q, or anywhere in the hidden set if W=0. This completion minimizes the next threshold because the map from hidden total to the next λ is nondecreasing. Define

    X = Σobserved (e−Lq)₊
    Y = Σobserved (Lq−e)₊ .

Since the first token contributes zero to X, its omission from the subsequent residual has no effect. The hidden excess is (Y−X)₊. Therefore child 1 is feasible iff

    e₁ / q₁ > L + u₁ max(X,Y) / Q₁ .

At fixed L the max term also equals half the sum of the observed absolute residual and the absolute value of its observed signed sum. Thus an implementation can use one mass reduction followed by one parallel pair of sums, with no root search. With sparse numerical intervals, lower-bound L from the lower mass and lower first ratio, lower-bound X using only remaining observed lower weights, and lower-bound Y by subtracting observed upper weights. The resulting threshold is monotone in L, since the downward slope of X is at most Q₁. Compare with the upper second ratio and keep uncertainty.

When only two candidate logits are observed, e₀>0 and u₀>0, write a=q₀/Q₀ and b=q₁/Q₁. The exact pair of inequalities becomes

    First feasible   u₀ a e₁ < (1−u₀ a) e₀
    Second feasible  u₀ a e₁ > b [1−a+u₁ a(1−u₀)] e₀ .

At L=e₀/(u₀q₀), if e₁/q₁>L then X=e₁−Lq₁ and Y=Lq₀−e₀. The X test is automatically satisfied since u₁q₁<Q₁. The Y test gives the second expression. At L=S/Q₀, X≥Y because W≥0. In this case prior rejection is possible at zero hidden mass and the second inequality already holds. The first threshold is strictly larger than the second for nondegenerate uniforms, so either or both may be feasible. Handle e₀=0 directly, when only the second is possible if e₁>0. With an empty hidden set there is no free z and the full decision is determined.

The draft can prepare two log thresholds from known q and u before the target hidden state exists. The target then needs a single weight-row contrast (w₁−w₀)·h and two guarded comparisons. Two rows must still be read. One vector subtraction per coordinate is charged in addition to a multiply and accumulate.

## Evidence

Run `python3 -B binary_rule.py >binary_rule.csv`, `sh run_binary.sh`, and `python3 -B binary_summary.py >binary_summary.csv` against the immutable stochastic binary files. Exact rational tests covered 9,216 pairs without other witnesses and 82,944 cases with one additional observed weight. They include ties, zero weights, zero uniforms, and W=0 with an unobserved token. On all 1,024 request-draw records the two formulas give exactly the same projected counts as the separately implemented scalar solver for both observation sets. The pair-only guarded contrast retains 10,644 rows, versus 10,512 at exact logits. The richer guarded reduction evaluates 3,019 rows, versus 2,913 at exact logits and 3,710 for our earlier conditional floor. Every reference path is retained. No wall-time advantage is inferred from these counts.

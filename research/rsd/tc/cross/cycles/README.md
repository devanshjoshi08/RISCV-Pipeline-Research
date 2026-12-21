# A realizable family in which static separation hurts dynamic learning

[The unrestricted bound](../bound/README.md) allows the feature and outcome to be chosen independently. Can a bad split actually occur when one branch writes its own history? Yes, even if the best fixed direction per key improves. This family uses a private table of unbounded capacity, immediate updates and no aliases. It concerns the raw recent word x, distinct from a folded pair of row and tag.

Let W ≥ 2, H ≥ 2 and M ≥ 0 be integers. Counters in 0 through 2H−1 predict taken at H or above and step one toward the outcome with saturation. Predict before each update. Compare indexing by the last W results against indexing by that word and b, the equality of the two most recent W-bit words. Define B(k) as 2W+k not-takens (N) then one taken (T). Repeat this period indefinitely.

    B(1)^M B(0)^H B(H)

Every length-W window other than zero has one T and is followed only by N. It makes no errors after training. At x=0 each block contributes W observations of N with b=0, then k observations of N and one T with b=1. Only x=0 contributes errors after convergence.

- **Static optimum.** With x alone the minority count per period is M+H+1. The b=0 child is pure. The b=1 child sees (NT)^M T^H N^H T, with M+H not-takens and M+H+1 takens. Labeling by the majority in each child saves exactly one error.
- **Pooled counter.** Each x=0 block subtracts W+k with clipping at zero and then adds one. Since W≥2, the state after a block decreases until it reaches 1 and stays there. All M+H+1 takens are wrong and every N is correct after convergence.
- **Split counter.** In the b=1 stream, each NT pair maps z to max(1,z). The following T^H N^H T maps the resulting z′ to min(H,z′+1). Iterating the period reaches H from any start. Starting at H, each NT pair causes two errors and returns to H. The H takens reach 2H−1 without error, then all H not-takens and the final taken miss. The total is 2M+H+1.

**The adaptive cost grows as M per period** while the static saving stays at one. The asymptotic extra errors per outcome as M grows are 1/(2W+2). For a positive control, use B(0) alone. Both children become pure, saving the one pooled error.

[Verification](verify.py) checks the full generated history and converged table states for all common starting states over [180 parameter choices](witness.csv). M=−1 labels the positive control. The [independent review](../review/README.md) recomputes the results. In [actual serialized TAGE RTL](../maskcheck/README.md) longer tables mask the affected votes in every tested case. This is a counterexample to an inference from static purity to adaptive accuracy, with no implication of a cycle penalty on an out-of-order processor.

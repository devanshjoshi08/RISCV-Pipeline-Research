# Finite history with a union of periods

Take the [theory notation](../theory/README.md) with nonempty P, 1 ≤ p ≤ K ≤ M = W−1 and common cap C ≥ W. Let B(i) count i-bit words matching at least one period in P, allowing vacuous matches when i ≤ p. Lengths count real events only and equal n when all n available bits match. Require zero-padded M bits and zero-padded W whenever every reported length is below K. Code positions are free.

**The minimum additional states over mature outputs are**

    F = (Σ from i=1 to M of B(i))/2 + B(C) − B(M).

Mature outputs are the labels on C-bit histories. Every such history is reachable. As in [the trie count](../theory/extensions.md) their number is

    2^M + Σ from i=M to C−1 of B(i) + (2^K−B(K))·2^(M−K).

To count new labels at each real length n < C, read words newest first.

* If n < M, any longer witness with the same recent M must have zero at position n. This contradicts a period still matching after that zero. Such words number B(n+1)/2 by complementation. In every other case zero padding directly gives a mature witness. This includes the vacuous-period edge cases because a period p > n always accepts another bit.
* If M ≤ n < C, every period still matching through n predicts the next older bit. Their common prefix is determined by M and any one such period. Opposite predictions leave no way for a longer witness to end both lengths at n. Otherwise choose one disagreeing next bit, or any bit when no period remains active, keeping the original prefix through n. When the W-bit condition is active and n=M, no period remains and the padded zero can be kept. Every matching word has one or two periodic children, so the conflicting words number B(n+1)−B(n). These differences telescope.
* Each new label has a length equal to n, ruling out shorter witnesses. Its finite word is recovered from M when n ≤ M and by periodic extension of M otherwise. The labels are sufficient online. Each period increments directly while its length is below p. Thereafter use the first-error recurrence. The next W bits depend only on the old padded M and the input.

The second term matters. For M=3, C=W=4 and P={2,3}, finite 010 reports (3,3). The two older-bit choices 0100 and 0101 give (3,4) and (4,3). No mature word works. For fixed separate caps ≥ W, replace each difference at n ≥ M by the difference using the same active set {p with C_p > n} at both n and n+1. Stop before the largest cap.

| P at W=30 and K=22 | F | Largest padded cap | Largest finite cap |
|---|---:|---:|---:|
| 2 | 57 | 157 | 142 |
| 1 through 5 | 650 | 157 | 144 |
| Divisors of 12 | 38,911 | 157 | 147 |
| 1 through 12 | 70,360 | 157 | 148 |
| 11 and 13 | 89,082 | 156 | 148 |

These examples have unique continuations by M. With B(i)=B(M) for i≥M, the finite bound is M + floor((B(K)·2^(M−K)−F)/B(M)) when at least W. Indexing the output classes suffices. Literal K may rule out even that construction. See [exhaustive small tests](classes.py) and [results](classes.txt).

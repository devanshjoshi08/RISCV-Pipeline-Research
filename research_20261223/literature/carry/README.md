# Reusing a probability row after speculative block rejection

23 December 2026. Analytical and finite-state checks only. No end-to-end performance claim.

## Closest work

- [Speculative Coupled Decoding, algorithms 2–3 and §4](https://arxiv.org/pdf/2510.24211#page=4) uses one iteration's target rows as the next iteration's proposals. It couples consecutive drafts to reduce context changes and keep later proposals useful. The maximal version runs modified rejection sampling at every position, commits through the first mismatch and retains the rest. Shared Gumbels can beat greedy pairwise agreement in their experiments. [SJD-PAC, algorithm 1](https://arxiv.org/html/2603.18599v1) similarly continues verification past the first miss, then adds proactive drafting. [SJD++](https://arxiv.org/pdf/2512.07503#page=4) uses confidence-based reuse.
- The decisive concurrent precedent is [Block Verification for Speculative Coupled Decoding, ICLR 2027 submission](https://openreview.net/forum?id=cLL6ddjWCC). [Its mirrored abstract, reviewer summary and author response](https://acceptodds.com/papers/iclr2027-49085) report a corrected suffix law and contrast fresh versus carried drafts. With Lumina-mGPT at window 64, authors report 892.1 target calls for fresh block verification, 550.2 for ordinary coupled decoding and 461.2 for their combined method. These are their numbers, unverified here. The official PDF required browser verification and the public metadata request returned 403. Our baseline reconstructs their described law from the public discussion. Verify their exact implementation, latest revision and assumptions before any priority claim.
- [Carryover Drafting §2](https://arxiv.org/pdf/2609.14717#page=3) and [ReTrace](https://arxiv.org/pdf/2608.29748#page=3) feed representations of discarded suffixes into trained drafters. [Understanding Target Probability Reuse](https://arxiv.org/pdf/2610.29210#page=1) asks when a previously computed row itself remains a valid target at the current context. Here a stale row is a known proposal, verified against a newly evaluated target on the corrected path. [RVQ position-aware speculative decoding](https://arxiv.org/html/2609.37007v1) uses separate codebook heads as drafters for an autoregressive depth loop with tree verification. It does not establish independence of target heads.
- [Sun et al.](https://arxiv.org/pdf/2403.10444) establishes the block acceptance law. [Sharpe](https://masharpe.wordpress.com/wp-content/uploads/2024/10/mrc_ref_rough_draft_2024_10_15.pdf#page=4) covers simultaneous maximal couplings on product trees. [Wang, O'Leary and Jacob, algorithm 5](https://proceedings.mlr.press/v130/wang21d/wang21d.pdf#page=5) is a related projection construction. See [the prior checks](../recoupling.md). The concrete issue here is which off-diagonal coupling to use to **carry** a suffix after block verification, including whether the stopped rows need posterior normalizers.

## One-row identities

Use finite alphabets, exact arithmetic and a fixed committed prefix. For any proposed row X with law q and target p, let z in [0,1] denote the *preceding* clipped prefix ratio. Write

    D = min(q, z p)           A = q − D
    C = z p − D              B = (1−z) p.

All equations are pointwise unless summed. D represents this row surviving in the accepted prefix, A the incoming mass at a backward visit, C the mass of correction here, and B the desired mass for the retained proposed row when the correction falls earlier. Conditional on a visit, X has law A/ΣA.

Use any unscaled maximal coupling of q and p with off-diagonal transport F having row sums (q−p)₊ and column sums (p−q)₊. At a visit with A(x)>0, do the following.

1. With probability (q(x)−p(x))₊/A(x), sample a partner y from F(x,·)/(q(x)−p(x)). Otherwise stop at this row, set Y=x, and continue backwards.
2. Given a sampled partner y, emit y as a correction at this position with probability C(y)/(p(y)−q(y)). Otherwise retain Y=y here and continue backwards. Only positive denominators are used.

The first skip has mass A−(q−p)₊ = min(A,B). Partner sampling transports the rest to (p−q)₊, of which C is emitted and B−min(A,B) is retained. Thus this procedure supplies C and B exactly, with maximum whole-row STOP identity Σmin(A,B) among all local transports preserving these measures. Equivalently the coupling pairs q×δ_CONT with p×Bernoulli_CONT(z), maximally matching the full augmented state and the row after discarding the flag. Across **all three statuses** the original unscaled coupling is recovered, since D+min(A,B)=min(q,p) and all off-diagonal mass follows F. The algorithm requires no scaled positive-part normalizer. This is the ungated first coin form of the [parent block verifier](../../cohort/BLOCK.md). Moving a factor z between the two coins without changing what is retained can break this result.

In the reconstructed posterior baseline, STOP is selected with constant probability α=(1−z)/ΣA among visits. Its conditional input is A/ΣA and maximal coupling to p yields at most Σmin(αA,B) whole-row STOP matches. The gap is strict whenever α<1 and any coordinate has 0<αA<min(A,B). No positive gap is possible for a binary alphabet. When C is nonzero the only mass left in A sits on one symbol. If C is zero α=1. A biased shortcut would couple q directly to p again at STOP even though the actual conditional input law has changed.

## Multiple rounds with retained proposals

A proof must respect which information is available at each position. Conditioning on the full stack of cached probability vectors can reveal earlier proposed tokens.

Index each round's active rows from 1 to K. Let H contain the committed prefix, completed round boundaries and any old records *only through the committed positions*. Let Cᵢ be a record for absolute column i including old drafts, current proposal Xᵢ and prior local randomness. Write Fᵢ for the information in H and records through i, with F₀=H. Maintain the invariant that qᵢ and pᵢ are determined by Fᵢ₋₁ and the conditional law of Xᵢ given Fᵢ₋₁ equals qᵢ. Here pᵢ means the true target along the current proposed prefix. It may depend on that entire earlier prefix. A fresh autoregressive draft satisfies the invariant. Window length and scheduling in this proof are fixed given H.

Take independent fresh coins Wᵢ for local transitions and a separate final full-survival draw. Compute z₀=1 and zᵢ=min(1,zᵢ₋₁ pᵢ(Xᵢ)/qᵢ(Xᵢ)). Let Rᵢ mean that the backwards traversal visits row i and Sᵢ that it passes i backwards, retaining Yᵢ. Then Rᵢ₋₁=Sᵢ. At the final position P(R_K | F_K)=1−z_K. If P(Rᵢ | Fᵢ)=1−zᵢ, conditioning on Fᵢ₋₁ gives incoming measure A at i since qᵢ(x)(1−zᵢ(x))=A(x). The one-row identities imply

    P(Sᵢ, Yᵢ=y | Fᵢ₋₁) = (1−zᵢ₋₁) pᵢ(y)
    P(correction at i equals y | Fᵢ₋₁) = C(y).

Summing the first equation proves the backwards induction. Surviving through row i contributes D(y) and correcting there contributes C(y), so the emitted mass at i is zᵢ₋₁ pᵢ(y). The event of emitting i has probability zᵢ₋₁, and all its predecessors are then the proposed prefix. This proves exact sequential output within the round. A fully accepted block can take a fresh target bonus with independent randomness, if the next row is available.

To prove the invariant across rounds, fix a column i that will be retained. Conditional on Fᵢ₋₁ and fresh W₁,…,Wᵢ₋₁, the first identity still holds by independence. On Sᵢ all remaining backwards decisions use only these earlier records and coins. Therefore for **any** possible next-round history and records strictly before i, the event realizing them and retaining i factors as Sᵢ intersected with an event determined by Fᵢ₋₁ and W₁,…,Wᵢ₋₁. Conditioning gives law pᵢ for Yᵢ. Store the old earlier records, including the old token at the correction, so the new proposal q'ᵢ=pᵢ(old prefix) is determined by those records. Store Yᵢ and the old column record locally at i. Thus the invariant holds with X'ᵢ=Yᵢ. New extension columns may be drawn freshly given their earlier records. Induction proves exactness across arbitrary numbers of rounds and fixed or prefix-controlled refills.

This argument excludes conditioning a decision at i on cached logits at later positions, on which other future tokens survived, or on any fresh randomness used at future positions. Adaptive selection based on such information requires a new proof. All coins can be scheduled in parallel if their probabilistic dependencies are unchanged. The proof assumes target numerics at equal prefixes are identical across batch shapes and that draft draws really use their recorded laws.

## Strict examples and limits

Run `python3 -B exact.py` in this directory. [The rational enumeration](exact.py) evaluates every path and compares the full output law to direct target sampling. [Recorded output](exact.txt) covers 72 additional fixed random binary and ternary model pairs.

For four rows, let q₁=δ₀, p₁=(2/3,1/3), q₂=(7/16,1/2,1/16), p₂=(1/8,1/2,3/8). Both models copy row 2 into row 3 and set row 4 to zero. Each call scores the remaining horizon. At row 2, z=2/3, A=(17/48,1/6,0), B=(1/24,1/6,1/8) and C=(0,0,3/16). The conditional retained identity given correction at row 1 rises from 89/200 to 5/8. Stale row 2 is always accepted in the second call, and stale row 3 is accepted precisely when its conditioning token stayed the same. The only change in the second example is that context (1,1) now predicts 0 at row 3.

| Exact method | Expected calls, copy | Expected calls, changed context |
|---|---:|---:|
| First skip keeps x, second skip keeps partner | 11/6 | 2 |
| Constant STOP and posterior maximal update | 142/75 | 97/50 |
| Fresh suffix drawn from old target rows | 49/25 | 19/10 |

All three methods have zero total variation from the target. The measured call advantage of 3/50 reverses sign in the changed context. Two invalid controls have TV 3/50 for blindly reusing q and 3/68 for applying the conventional posterior after the fused verifier. The latter bug is invisible in all 36 binary models tested.

**Limits for projected costs.** For product q,p an unscaled tree coupling maximizes agreement on the chosen laminar groups across all statuses. Conditional STOP agreement of a strict subgroup need not be maximal. Let q_A(0)=1/2, p_A(0)=2/3, q_B(0)=3/4, p_B(0)=1/4, z=1/2 with independent bits. The unscaled joint and head-maximal transport sends 5/24 from 00→01, 1/6 from 10→01 and 1/8 from 10→11. The second coin assigns a third of each transfer into 01 to correction. Then P[A unchanged | STOP]=7/9. Assigning the entire correction 1/8 at 01 to the 10→01 transfer raises this to 11/12, while preserving whole-row STOP maximality and the same unscaled coupling.

**Crossing groups.** With three independent bits and respective probabilities 1/3 and 2/3 of a one in q and p, each mixed pair has identical probability in both laws. Maximality for AB and BC forces a proposal 010 to stay unchanged, yet q(010)=4/27 exceeds p(010)=2/27. The two crossing pair promises are impossible together. Choosing a different tree after seeing the proposed tokens can alter marginals. See the [independent product audit](../../audit/product_check.py).

**Leaking future rows.** In the same four-step examples, selecting the fused kernel at a position only when the next cached target assigns probability above 1/2 to symbol 1, and the posterior kernel otherwise, gives TV 3/50. Both component algorithms were exact separately. The later probability row reveals the current draft token. The resulting error was invisible in all 36 binary models and detected in 20 of 36 ternary models in [the enumeration](exact.txt).

## Reassigning the second coin without changing the output law

For fixed y, the conditional source of a partner draw is F(·,y)/(p(y)−q(y)). An exact reverse sampler can draw m−1 additional sources from that same distribution with independent coins. For independent positive residuals this is a categorical draw from normalized (q−p)₊. A symmetric product construction allows reversed sampling by exchanging p and q. Check this symmetry for the particular implementation used. Take a fixed score of each source, y and the preceding history. For example, use the number of mismatching codebooks. Rank all m sources from highest to lowest score, breaking ties uniformly. Let g=C(y)/(p(y)−q(y)) and r be the one-based rank of the actual source. Mark CONT with probability

    clip(mg − r + 1, 0, 1).

The sources are exchangeable given y, so the actual rank is uniform and the mean correction probability remains g at every y. Whole-row STOP identity and the unscaled transport are unchanged. For two sources this amounts to g plus min(g,1−g) times the sign of the score difference, an average over ties. No reverse sample is needed for a deterministic coin. This allows assigning a greater share of expensive changes to the emitted correction. Whether a high score is really more costly for a retained suffix than for an emitted correction is an experimental question.

[An exact calculation](projected.py) for the preceding two-bit example uses the A mismatch as the cost. Conditional A preservation rises from 7/9 without reallocation to 68/81 with one reverse draw, 637/729 with two and about 0.9160 with 63. The limiting optimum in this case is 11/12. The [recorded results](projected.txt) check the correction and STOP marginals separately. These are analytical controls, with no case yet made for the runtime overhead.

# Which speculative children could still be accepted?

10:14 UTC, Dec 23. The proposed result concerns partial observation of an existing verifier, not a new sampling distribution. [Successive sampling and RRS](https://arxiv.org/pdf/2502.18779) have strong prior art. See also [RSD](https://arxiv.org/pdf/2402.14160), [Sequoia](https://papers.nips.cc/paper_files/paper/2024/file/ea1f5f0878d43ff4fb8bf64ef4a2326c-Paper-Conference.pdf), and [target reuse](https://arxiv.org/pdf/2610.29210). This restricts calculations at one prefix. The [audit lane's observation](../audit/REJECT_PROTOCOL.md) was the starting point. A faster first-feasible-child speculative replay can also use a weaker test. The most selective mathematical rule need not be fastest.

## Claim to challenge

A parent has ordered children drawn without replacement from unnormalized nonnegative proposal weights q. Every child has positive proposal weight. All children's unnormalized target weights e are known, as are those of optional witnesses. All other tokens are hidden. Assume only nonnegative unknown weights with nonzero grand total, no other constraints. Proposal weights and uniforms 0 ≤ u < 1 are fixed. Eligibility means the child could be **the first accepted** for at least one choice of hidden target weights. The first accepted child uses the strict ratio test. On rejection the next proposal excludes the rejected token, and the target becomes the normalized positive part of current target minus current proposal.

Let R_j include the surviving tokens before deciding child j, Q_j their total q, W the hidden total q, and r_j=e_j/q_j. Indices start at zero. For an actual target let H(x) = Σ_hidden max(x q_i,e_i). Beginning with λ₀=0, define on the hypothetical all-rejection sequence

    λ_{j+1} = [Σ_{known∩R_j} max(λ_j q_i,e_i) + H(λ_j)] / Q_j
    d_j = (1−u_j) λ_j + u_j λ_{j+1} .

While the actual path keeps rejecting, its target weights are proportional to (e_i−λ_j q_i)₊. This follows by subtracting q/Q_j from the normalized target. Each rejected child has zero subsequent mass. Thus the first acceptance is exactly the first r_j > d_j. The algebraic recurrence stays defined after this point as well.

**Scalar completion.** Replace H(x) by H_z(x)=max(xW,z). This corresponds to assigning hidden mass z in proportion to hidden q when W>0. For W=0 assign z arbitrarily to a hidden token. If nothing is hidden only z=0 is allowed. Denote the resulting sequence by f_j(z). Every possible first accepted index can be attained by such a completion, even if the actual hidden weights are highly concentrated.

Proof under review. Assume hidden tokens exist. All f_j are continuous and nondecreasing in z. Each f_j for j≥1 is unbounded. For any actual completion construct nondecreasing z_k so that f_k(z_k)=λ_k and f_j(z_k)≥λ_j for all j<k. Take z₀=0 and z₁=H(0). For k≥1, equality at k and the earlier inequalities imply z_k≤H(λ_{k−1}), since each known contribution in the step to k is at least its actual value. Also λ_k≥λ_{k−1}. Therefore both z_k and λ_k W are at most H(λ_k). At z_k, f_{k+1}≤λ_{k+1}. Increase z from z_k until equality for k+1. Continuity guarantees existence, and nondecreasing f_j preserve the prior inequalities. For a child k that actually accepts first, z_k preserves every prior rejection, matches λ_k and cannot increase d_k. Thus that child still accepts. For k=0 use H_0(0)=0. The converse holds because each scalar completion is itself allowed.

**Decision rule.** Write d_j(z) with f in place of λ. Earlier rejection j requires z≥z*_j, where z*_j is the least z≥0 having d_j(z)≥r_j. If the set is empty take infinity. A child k is feasible iff the largest such earlier threshold (initially zero) is finite and d_k at that mass is strictly below r_k. This is exact for the set of completions, not a statement that the actual distribution is proportional. Scalar completions may differ between children. Zero weights matter. A child qualifying at any z has positive target weight, which excludes the all-zero distribution. Conditioning on other side information about the hidden logits can shrink the feasible set.

**Numerical version.** For score intervals bracketing the dense target, use upper endpoints to compute d_j and lower r_j when finding necessary earlier rejection thresholds. This relaxes the scalar constraint, since d_j is monotone in each weight. Keep a lower endpoint on each root search. For the current candidate use lower endpoints in d_k and an upper r_k. Retain uncertainties. Intersect with the audit conditional lower bound. Use a closed form for the first threshold max(0,Q₀ r₀/u₀−Σ_known e). For the first zero uniform, r₀>0 precludes all later choices. Hardware costs depend on width. No extra scalar root solves for binary trees.

## Planned falsification

- Compare against direct arithmetic on small exact-rational instances with zeros, ties, concentrated hidden mass, hidden tokens with zero proposal probability, and more than two proposed children. Test completeness against an independent solver when tractable.
- On the audit lane's binary and four-way stochastic draft fixtures, recompute the sparse projections and whole-tree survival independently. Compare unconditional, prior-conditioned and scalar feasibility for sibling-only, context and richer observations. Retain the exact same children, uniforms and vocabulary as inputs. Check every emitted path against the independent normalized reference. Quote the incremental effect and compare to simple replay.
- Seek the closest known algorithm, failure on top-k renormalization or otherwise modified proposal grammar, and the actual data movement cost before escalating.

## Checks and limits · 10:22 UTC

The [small solver](challenge.py) assigns each hidden weight independently in linear real arithmetic. On each failed Bernoulli it subtracts proposal probability times current residual mass and takes positive parts, with no scalar completion. It agrees with a rational supporting-line solver on 5,528 candidate queries from 1,946 cases. These include 415 cases without hidden tokens, 396 with hidden W=0, 646 with multiple positive hidden proposal weights, and uniforms of zero. [Log](check.csv). An earlier [direct normalization check](exact.py) covers 77,959 reached candidate decisions with 11,339 exact ties and checks weaker conditional rules. Its 1,296 small instances have only one hidden token. A [separate binary reduction](../audit/binary_rule.py) exercises exact and guarded cases.

**Model panels.** [Independent computation](test.cc) uses archived target hidden states, draft exit states, context IDs, the model output weights and the same counter-based random draws. It regenerates both full projections, draws each sibling, performs rejection by subtracting scaled proposal mass directly, and compares the emitted path files byte-for-byte with the audit lane. All 4,801 emitted tokens agree across 2,048 requests, as do all 12,288 compared viability counts ([hashes](parity.csv)). Each panel reuses 16 trees × 16 acceptance draws, eight context snippets each in two lengths, two exits and two model families. This is correlated small-model coverage. The calculation uses Accelerate CPU matrix products. The operational viability test uses sparse SDOT with the same norm envelope as the audit lane, including a small conservative numerical margin. Floating point stability is conditional on the matched compute backend. It is not a universal statement of bitwise identity across kernels.

[Results](results.csv). Scope 0 observes only proposals, 1 adds context, 2 adds up to 32 top draft tokens. Guard 0 uses an ideal sparse read from the actual dense target. Guard 1 uses the bounded sparse operation. For each width the totals below cover 1,024 requests. Counts are rows requiring a dense output projection for a one-pass subtree, excluding body and sparse scoring costs.

| Width | Scope | Unconditional | Prior rejection bound | Scalar plus prior | Actual path rows |
|---:|---|---:|---:|---:|---:|
| 2 | Siblings | 34,104 | 13,248 | 10,741 | 2,470 |
| 2 | Context | 9,464 | 5,883 | 4,514 | 2,470 |
| 2 | Rich | 4,310 | 3,710 | 3,019 | 2,470 |
| 4 | Siblings | 32,337 | 11,150 | 7,922 | 2,331 |
| 4 | Context | 10,612 | 6,411 | 4,250 | 2,331 |
| 4 | Rich | 5,141 | 4,187 | 3,014 | 2,331 |

**Cheap variant.** One first-rejection mass lower bound, max(0, Q₀ r₀⁻ / u₀ − Σ_known e⁺), already captures most of the benefit. Substitute this as a hidden witness while propagating the independent conditional floor. To avoid a root solve for subsequent rejections, bound the growth in f with increasing hidden mass. Set D₀=0 and D_{j+1}=[1+(Q_j−W)D_j]/Q_j. Each update has slope ≤ D_{j+1}. The branch using z has at most this slope by the Lipschitz property of max, while the branch using W f has slope ≤ D_j ≤ D_{j+1} since W D_j≤1. If upper-score d_j(z) is below the necessary lower r_j, raise z by (r_j⁻−d_j⁺(z))/[(1−u_j)D_j+u_j D_{j+1}] with slack. From this point recalculate the lower thresholds. Up to that crossing, f_t≤r_j for t≤j, so observed masses with e_i⁺>r_j⁻ q_i may also be subtracted from movable q in the growth bound. [Variants](fast.cc) and [counts](slope.csv). Width four, rich scores, base 4,187 → first mass 3,115 → one slope step 3,019 → two sharpened steps 3,014, matching the bisection control in this sample. Combining the conditional floor and hidden lower mass in the same recurrence can be marginally stronger than intersecting the two tests at the end. The exact arithmetical rule only applies to point-valued witnesses.

**Decision.** A meaningful reduction in arithmetic has weak evidence of incremental hardware benefit over simpler policies here. Each request alone padded to 16-row tiles erases nearly all rich gains. The [independent GPU tile experiment](../frontier/select/ceilingview.py) even grants free scanning. Capping at 32 rows with replay packs every rich B4 late batch into a single tile under both methods. First-feasible-child replay is also competitive. No end-to-end acceleration claim. The characterization of partially observed acceptance remains a candidate theoretical contribution subject to further prior-art challenge. [Existing fixed-step divergence bounds](https://arxiv.org/pdf/1508.00335#page=11) motivate studying multiple steps together. Uniform restarts, truncated target renormalization, deterministic candidate selection and other verifiers require separate analysis.

Reproduce from the research directory with the [pinned solver](../congruence/PLAN.md), [audit panel preparation](../audit/REJECT_RESULTS.md) and the local model fixtures.

```sh
python3 -B envelope/exact.py >envelope/exact.csv
python3.14 -B envelope/challenge.py >envelope/check.csv
sh envelope/run.sh
python3 -B envelope/report.py >envelope/results.csv
sh envelope/fast.sh
python3 -B envelope/fast_report.py >envelope/slope.csv
```

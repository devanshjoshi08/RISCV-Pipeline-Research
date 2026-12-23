# Jointly optimizing accepted length and subsequent draft stability

11:24 UTC. This builds on [the bounded block verifier](../cohort/BLOCK.md) and [the real-model conditional effect](../cohort/REPAIR.md). [Speculative Coupled Decoding](https://arxiv.org/abs/2510.24211) already updates a speculative window with maximal or shared-Gumbel coupling. [A reported submission](https://acceptodds.com/papers/iclr2027-49085) combines block verification with posterior correction of surviving drafts. Primary paper access remains to be verified. Need distinguish the new kernel from its closest prior. No novelty claim from the general objective.

## Rule

Work in a sliding window of K proposals, each a product of H independent heads conditional on earlier latent history. Call the existing proposal law q, the target given the draft prefix p, and a sampled draft x. In the current pass form z₀=1 and zᵢ=min(1,zᵢ₋₁rᵢ) with rᵢ=p(x)/q(x). The last proposal is accepted with the whole block when a fresh coin passes z_K. In that case commit all K and extend the tail. Otherwise visit j from K down to 1. Given z=z_{j−1},r=r_j and arrival at j (which implies z_j<1), do the following.

* With probability [1−r]₊/(1−zr) sample a replacement y from any ordinary unscaled maximal mismatch at x, and let t=q(y)/p(y). Otherwise retain x for the next pass and continue backward.
* With probability [z−t]₊/(1−t) commit the first j−1 inputs and corrected y. Stop. Otherwise keep y as a proposal for j in the next pass and continue backward.
* Every retained proposal's new distribution is the old target p at that position. This law refers to the **old proposed prefix**, not the corrected one. Later actual use requires the next verification.

At z=1 a reached mismatch always corrects and at z=0 all remaining slots update but defer. The method is not equivalent to coupling all suffix positions independently under an unconditioned draft law after classical BV. It changes the law of the rejection position given the draft. Use an unobserved tail determined by earlier state only. No early exit, scheduling or logit peeking based on future slots.

## Argument to audit

Condition on all latent history strictly before j, including past proposal paths at those positions, earlier schedules and prior pass boundaries. Assume x's law given this prefix is q. Reach j with mass A=[q−zp]₊ by backward induction. Split A into three transfers.

1. Keep original x on a deferred slot with mass A−[q−p]₊ = min(A,(1−z)p) at each x.
2. Route [q−p]₊ to [p−q]₊ using the unscaled mismatch kernel. From its output y commit with mass [zp−q]₊.
3. Defer all other replacement outputs. Together with the kept originals their y measure is exactly (1−z)p.

Thus deferred j conditional on earlier latent variables is distributed as p. Integrating j supplies exactly the previous reach probability 1−z. Decisions on earlier positions involve no further information about j. Therefore conditioning on the resulting boundary and updated earlier positions preserves the triangular invariant for each retained slot in the next pass. The usual accepted-length and emitted-token law follows from the commit mass. When a full accepted block needs a bonus one can use a fresh target draw. In the no-drafter experiments use K evaluated rows including any correction, commit at most K. A fresh extra slot initialized from an arbitrary law is a valid bottom position, but allowing a random artificial slot to compete can alter the exposure of existing proposals. Compare like for like.

In deferred slots the pointwise probability of keeping x cannot exceed min(A,(1−z)p). The first step saturates this bound in every state. Across *all* positions, treating earlier committed unchanged tokens as matches, the off-diagonal transitions equal those of the unscaled maximal kernel and no other changes occur. Thus expected whole-row revisions attain total variation simultaneously with the BV prefix bound, and a product kernel can attain the same property for every prescribed subgroup of heads. This does not imply maximal retention of every sub-head conditional on the row being deferred, minimum downstream model distance, or minimum runtime.

## First experiment

Use the existing eight-head unconditional MusicGen Stereo Small forward pass. Compare ordinary fresh residual, per-head MRS, whole-row MRS with independent surplus, a bounded head-preserving maximal kernel, shared Gumbels on old proposal updates, and the new coupling. Fixed initial prefix, width and total output length. Compare total forward passes per independent sample and active columns, with logit validation on the actual committed history. Only charge speeds once numerical alignment, stale state, batch shape and strong baselines are resolved.

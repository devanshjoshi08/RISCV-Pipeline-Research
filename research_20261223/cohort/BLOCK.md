# Block verification using a mismatch and a stop flag

11:06 UTC, 23 December. A proposed algorithm for *exact block verification* of an autoregressive sequence whose per-step token is a vector of conditionally independent heads, or more generally any step with a tractable unscaled maximal coupling. The most important overclaim to avoid is conflating block verification, already optimal in its published assumptions, with the problem of implementing it for a large joint alphabet.

## Existing baseline and notation

Following [Sun et al., ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/file/3e710b42b1a9ed898f607ec0f4fcc971-Paper-Conference.pdf), fix an autoregressive proposal path x₁…x_K drawn from Q. Let Pᵢ and Qᵢ be the target and proposal conditionals given the shared earlier draft prefix. They can depend on all earlier heads. Only their values on that path are available. Compute

    z₀ = 1
    rᵢ = Pᵢ(xᵢ) / Qᵢ(xᵢ)
    zᵢ = min(1, zᵢ₋₁ rᵢ).

The total mass of passing the first i positions at any specified prefix is Q(x₁…xᵢ) zᵢ. The desired probability that the verifier emits exactly x₁…xᵢ₋₁ then a replacement y instead of continuing the draft is

    Q(x₁…xᵢ₋₁) [ zᵢ₋₁ Pᵢ(y) − Qᵢ(y) ]₊.                  (1)

All accepted drafts are followed by one fresh target bonus where applicable. These masses define the ordinary block verifier's joint output of accepted length and emitted tokens, marginalized over the unused proposed suffix. Its acceptance coins and correction law conditional on the **entire** draft can differ. The standard equations need the sum of the positive part across the alphabet for both acceptance and corrected draws. For a one-step alphabet of H heads each with V symbols, literal summation is over V^H tuples. This is a challenge for that implementation, not an assertion that every alternative requires enumeration.

## Backward rule

With probability z_K emit the whole draft and fresh target bonus. Otherwise visit i=K,…,1 until a correction is emitted. At step i write z=zᵢ₋₁, r=rᵢ. The event of reaching i has positive probability only if zr<1. Choose one of these equivalent implementations with independent random draws for every trial.

1. **Augmented coupling.** Draw the target side of a maximal coupling conditional on a mismatch for the given input (xᵢ,CONT), source Qᵢ times point mass CONT, target Pᵢ times Bernoulli flag with probability z of CONT. If flag is STOP, discard every sampled coordinate at this position and move backwards. If it is CONT, return the first i−1 proposals followed by the replacement vector. A [bounded product merge](IDEA.md) over the heads and flag implements the mismatch using no exponential table.
2. **Thinning.** Skip this position when r≥1 or z=0. Otherwise with probability z(1−r)/(1−zr), sample y from the ordinary *unscaled* conditional mismatch kernel of a maximal Qᵢ→Pᵢ coupling at xᵢ. Given y, accept the correction with probability [z−t]₊/[z(1−t)] for t=Qᵢ(y)/Pᵢ(y)<1. A failed coin means move backwards. At the first position z=1, so both tests always pass when that position is reached. The skip bound is optional. Their combined probability given the potential partner is (1−r)[z−t]₊ / ((1−zr)(1−t)). This formula needs no normalizing constant for the scaled residual. It does need a correct unscaled mismatch sampler.
3. **Rejection baseline.** Propose STOP with probability 1−z, otherwise y from Pᵢ. Accept STOP immediately. Accept an ordinary proposal with probability [1−Qᵢ(y)/(z Pᵢ(y))]₊, repeating on failure. This gives the correct scaled measure after normalization over both flags. Its runtime is unbounded and conditional draw counts can be substantial when the mass is small. It is an essential control. Unconditional expected work can be much smaller than this tail suggests.

Given fixed path data and appropriate independent draws, one may compute the local correction at each position in parallel, then choose the **last** surviving position if the full draft was rejected. Unreachable cases need no draw. Positions with zᵢ=1 following a rejected suffix cannot be passed over by the backward recursion because at the next step z=1 gives guaranteed success on mismatch. For products of heads use the appropriate extra head or the thinning rule. The latter also handles arbitrary unscaled maximal kernels.

## Proof

Condition on the draft through i, integrating all later proposals and random decisions. The probability of reaching i is 1−zᵢ, initially true at K. For fixed preceding prefix, write p,q for the two next conditionals. Reaching i with step x therefore contributes incoming measure [q(x)−z p(x)]₊; the proposal puts no mass on STOP. The off-diagonal part of a maximal coupling with the augmented target moves this measure to [z p(y)−q(y)]₊ on ordinary outputs and 1−z on STOP. Marginalizing discarded coordinates gives the inductive reach probability for i−1. The emitted mass is exactly (1), proving the claim. A mismatch flag sampler using some other maximal coupling could assign a different residual conditional on x and still yield these same output masses.

For thinning, the first test changes the incoming measure to z[q(x)−p(x)]₊. An unscaled maximal mismatch kernel carries this to z[p(y)−q(y)]₊. The second test converts precisely this to [z p(y)−q(y)]₊. By conservation the remaining incoming mass is 1−z. No enumeration, rejection loop or future-state target evaluation is involved if the unscaled partner is bounded. Conditional on common prefixes all local acceptance tests must use independent random draws. Randomly changing the model itself with batch layout is outside this statement.

## Gaussian corollary to challenge

For equal-covariance Gaussians with distinct means, the usual reflection mismatch partner has inverse likelihood ratio t=r. Reflect in the whitened mean-bisector plane. The combined probability becomes [z−r]₊/(1−zr). Thus a backward scan of **scalars** identifies the single position requiring reflection. This uses the same output mass as the scaled positive-part verification rule, with no Gaussian CDF, truncation, root search or scalar residual sampler. Selection depends on the proposed vector via r. This must be compared directly to [Accelerating Speculative Diffusions via Block Verification](https://arxiv.org/abs/2606.13426), especially its assumptions for excluding deterministic affine corrections. We do not claim that the reflection transformed under that paper's fixed acceptance kernel has the desired conditional law. Here the acceptance event and choice of corrected row explicitly depend on the proposal.

## Next falsification tests

Prove or reject consistency with prior algorithms, including hierarchical and maximal recoupling variants. Check tiny dependent paths with exact rational arithmetic and degenerate supports, verify a floating implementation against known output masses and the Gaussian density analytically and numerically. Compare against standard rejection, a strong unscaled product-maximal verifier, independent per-head acceptance, explicit scaled sums on tiny alphabets and other low-overhead competitors. Actual speedup requires real distributions and favorable draft, target pass, synchronization and recovery costs. No architecture result is claimed.

## Prior and boundary evidence, 11:09 UTC

The local thinning algebra follows [Wang, O'Leary and Jacob, AISTATS 2021, Algorithm 5](https://proceedings.mlr.press/v130/wang21d/wang21d.pdf). Take Q as a proposal with unconditional acceptance and P as a proposal accepted with fixed probability z, with all rejections mapped to STOP. The nonmatching proposal transfer exactly recovers the second gate. Do not claim discovery of general maximal transport or this isolated operation. The candidate contribution is the **backward application** to implement block verification, its bounded structure and whatever performance evidence survives strong controls. [Sharpe](https://masharpe.wordpress.com/2024/10/08/full-pseudocode-for-sampling-from-a-simultaneous-maximal-coupling-of-bayesian-networks/) covers product recoupling in expected time.

[Independent exact tests](../audit/product_bv.py) checked 900 small models including degenerate support, 3,820 draft paths and 6,055 output atoms, including a completion to a fixed number of target outputs. The joint accepted count and emitted sequence agree with standard BV. [Counterexamples](../audit/product_bv.txt) give 1,227 differences conditional on the full draft. A fixed random transcript or distribution of discarded data is not a claimed invariant. The [diffusion paper, Appendix F](https://arxiv.org/pdf/2606.13426#page=31) rules out constant-Jacobian deterministic corrections under its specified rejection selection. Our correction location and the draft vector are dependent even after conditioning on prefix acceptance, changing that premise.

## Gaussian tests preregistered here

Draw a short autoregressive scalar sequence with varying state-dependent means and standard deviations, common variance within each row. Vary drift size and sign, force duplicate conditional laws in one test, exercise blocks of length one, four and eight. Compare the reflected backward sampler, published block moment/quantile formulas, a rejection baseline with deterministic shortcuts for unit carry and an unscaled per-token baseline. Check marginal target innovations, squared norm, cubics, adjacent products, empirical CDF, accepted lengths, joint support and discrepancies against estimated Monte Carlo standard errors across runs. Separate verification timing from full model costs. Never compare verification alone against full generation. No rendered outputs.

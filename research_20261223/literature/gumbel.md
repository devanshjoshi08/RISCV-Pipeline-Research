# Grouped language-model output traffic under shared Gumbels

## Separate tree-verification lead

In a deterministic argmax or fixed-noise categorical target walk, only the highest-scoring offered child at a parent can ever be chosen. Thus exact child-edge scoring can remove other subtrees from the final head. An unoffered token can still win, so the retained path requires full-vocabulary checks, including a final bonus prediction at its leaf. If sparse score arithmetic differs from the final projection, keep every child whose upper perturbed score reaches the best child lower bound, including ties. Logit transformations and history constraints must agree. General rejection-based speculative sampling uses normalized acceptance probabilities and lacks this guarantee.

[DICE §G.2](https://arxiv.org/pdf/2611.27891) uses shared randomness to guide draft trees, with a target Gumbel choice at every node. [Pando](https://arxiv.org/pdf/2611.32269) uses noise in draft pruning. [MicroSpec](https://arxiv.org/pdf/2605.26444) shrinks the draft vocabulary and still verifies with the full vocabulary. [Target-budget-driven sparse drafting](https://arxiv.org/pdf/2612.17739) skips projection positions for the drafter. SGLang implements [candidate-row gathers in DSPINE drafting](https://github.com/sgl-project/sglang/blob/ee2f7f12a7580a1aa145a1635f2cb1058424b9d2/python/sglang/srt/speculative/dspine_components.py#L471-L508) and [per-row target verification](https://github.com/sgl-project/sglang/blob/ee2f7f12a7580a1aa145a1635f2cb1058424b9d2/python/sglang/srt/speculative/eagle_utils.py#L1002-L1025). No explicit target-edge-first collapse of this kind was located in this screen. Hold the tree and target-body computation fixed, charge sparse gather, exact or guarded dots, path compaction and the dense weight traffic floor, and measure actual overlap.

## Substantial prior overlap

[The Round Complexity of Exact Sampling with Interval Weights, 14 Dec 2026](https://arxiv.org/pdf/2612.22215), Lemma 1 and §§5.1–5.2 cover the central stochastic procedure. It quantizes dense vectors, obtains Cauchy residual bounds, uses common exponential clocks, screens against all lower scores, reads the noisy midpoint winner first, then resolves remaining contenders. A guard prefix and cached rejection are alternatives. It tests several dense and text collections, including GloVe. Its group-touch lower bound assumes returned items must be acquired, which need not hold if a language model returns only a token ID. [A* Sampling](https://www.cs.toronto.edu/~cmaddis/pubs/astar.pdf) already combines perturbed maxima with upper bounds.

[SpecPilot](https://arxiv.org/html/2611.02501v1) reports the INT8 certified greedy head speeding up on H100 and slowing down on RTX PRO 6000. [OARC+, §3](https://www.mdpi.com/2078-2489/17/11/1054) includes the exact-query symmetric residual baseline, blockwise upper bounds, signed controls, ties and floating-point guards. [SiftMax, §4](https://arxiv.org/pdf/2612.00706) stores split precision for one-bit filtering and selective refinement. [CoMPAQt](https://www.ddana.net.technion.ac.il/files/2025/10/oopslab25main-p551-p-3c52fc33af-162586-final.pdf) uses progressive precision to preserve classification. Compare against [FlashSampling](https://arxiv.org/pdf/2603.15854) for exact categorical throughput. Top-k truncation ranks unperturbed values before sampling. Gumbel top-k returns draws without replacement and has a different contract.

## Cost derivation for the uncapped incumbent-first rule

Write \(a,z,u,l\) for approximate, authoritative, upper and lower logits with \(l\le z\le u\). Draw independent unit Gumbels \(G_i\) shared across all stages and add \(T G_i\) for \(T>0\). Let \(j\) maximize \(a_i+TG_i\). Read its authoritative score once. A different row \(i\) survives the incumbent if \(u_i+TG_i \ge z_j+TG_j\). This rule does **not** also condition on the maximum lower score. With nested tail and exact stages use \(u_4\) for the tail and \(\min(u_4,u_8)\) for the authoritative fetch.

Set \(p=\mathrm{softmax}(a/T)\). With \(E_i=\exp(-G_i)\), the clocks \(X_i=E_i/p_i\) are independent exponentials of rate \(p_i\). First arrival \(s\) has rate one and is independent of the winning index \(j\sim p\). Conditional on \(j,s\), all other arrivals are \(s\) plus independent exponentials of their original rates. Row \(i\ne j\) survives exactly when its residual clock is at most \(s[\exp((u_i-a_i+a_j-z_j)/T)-1]\).

For a physical block \(B\), set

\[
D(B,j)=\sum_{i\in B,\ i\ne j}p_i\max\{0,\exp((u_i-a_i+a_j-z_j)/T)-1\}, \qquad F(d)=d/(1+d).
\]

Given \(j,s\), the probability of zero non-incumbent survivors is \(\exp[-sD(B,j)]\). Integrating over \(s\) gives the following marginal probabilities.

* For a tail block bypassed by the incumbent, charge \(\sum_j p_j F(D(B,j))\). Other rows sharing its block can still force a read.
* For an authoritative block charge \(\sum_{j\in B}p_j+\sum_{j\notin B}p_j F(D(B,j))\). The incremental second-round charge omits the first term if the incumbent block remains resident.
* Across independent draws with distinct fixed inputs, union the per-input probabilities as \(1-\prod_t(1-P_t(B))\). This is inapplicable without further conditioning if query generation depends on earlier draws.

The oracle charges a block when some upper beats the true winner. Its marginal is \(\sum_{i\in B}e^{u_i/T}/(\sum_{i\in B}e^{u_i/T}+\sum_{i\notin B}e^{z_i/T})\), matching the one-draw form of Lemma 1 above. The chance that the additional lower screen ever tightens the incumbent is obtained by replacing \(u\) with \(l\) for the full-set **tail** formula. A zero value makes the uncapped and capped counts equal almost surely. Inserting \(z\) instead gives the probability that original and approximate noisy winners differ.

The [C++ model](gumbel.hh) evaluates all incumbents exactly at zero bin width. At positive width it bins \((a_j-z_j)/T\) and replaces the external incumbents in each bin by its minimum and maximum, a monotone bracket. In-block incumbents are evaluated individually. The bounds concern integration over real continuous Gumbels with fixed logits. The implementation uses ordinary double arithmetic with finite scale factors and does not certify floating-point dot products or finite pseudorandom clocks.

## Reproduction

Run from this directory. The second command group uses the existing local model cache and [the original projection code](../frontier/select/cert.hh) from the [pilot](../frontier/select/pilot.sha256).

~~~sh
mkdir -p .work
c++ -O3 -std=c++17 gumbel_check.cc -o .work/gumbel_check
.work/gumbel_check > .work/fresh.csv
cmp gumbel_check.csv .work/fresh.csv
c++ -O3 -std=c++20 -ffp-contract=off gumbel_real.cc -framework Accelerate -o .work/gumbel_real
(cd ../frontier/select && VECLIB_MAXIMUM_THREADS=1 ../../literature/.work/gumbel_real) > .work/fresh_real.csv
cmp gumbel_real.csv .work/fresh_real.csv
~~~

The [synthetic check](gumbel_check.csv) compares 468 quantities against direct maxima over nine million two-input draws, covering equal logits, unequal groups and tightened upper/lower envelopes. Maximum absolute probability discrepancy was 0.002815 and maximum standardized discrepancy was 3.14. The [workload check](gumbel_real.csv) uses ACT16, groups of 64 and 16-row transfers on three prose positions, at three temperatures and 512 independent draws per case. All 18 means were within 2.8 Monte Carlo standard errors of the corresponding brackets. The lower cap never tightened in those cases. At temperature 1 the expected tail reads span 777–2,272 of 3,072 blocks and the expected authoritative reads span 1.51–1.84. These checks exercise the cost calculation only. They reuse the pilot's logits, offer no independent model validation and establish no timing or novelty claim.

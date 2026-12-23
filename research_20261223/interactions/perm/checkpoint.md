# Guided unmasking with a sparse vocabulary head

23 December 2026. Independent models, exact finite checks and conditional single-event acceptance diagnostics. All scores below refer to the local model and stated trajectory. These tests establish no timing benefit, answer-quality benefit or priority.

## Reference

Read [MDLM OpenWebText](https://huggingface.co/kuleshov-group/mdlm-owt/tree/d0958fa851335ece6c15260ce0025f030673c0fb) weights directly with a checked SHA-256 and local [Torch parser](mdlm.py). No remote code imported. From this directory run the following after the parent [weight fetch](../../order/fetch.py).

```sh
sh reference.sh
sh cpu.sh precision.py > precision.txt
```

The CPU-only run uses FP32, explicit attention, standard layer normalization and split-half rotary embeddings, all 12 blocks, always-zero time and the complete 50,258-way projection. [Twelve gathered positions](reference.txt) from a 2×128 control were compared to the parent's initially archived MLX run, max logit discrepancy 0.10455 and one differing most-likely non-mask token. [CPU FP64 control](precision.txt) puts the same float32 implementation within 2.17e-5 of FP64. With reduced-precision matrix multiplication disabled in MLX the [parent comparison](../../order/compare-exact.txt) reaches max 2.77e-5, no flips. The data interface audit.ref is contiguous little-endian float32 [2,6,768] after final norm and modulation, [2,6,50258] logits and [2,6,768] before final norm. Torch and MLX are independent local rewrites of the same public model. Neither is a bitwise claim about the original mixed-precision release.

## Relevant laws

[SpecCTMC](https://arxiv.org/html/2611.08362v1) uses uniform still-masked position followed by a token from its categorical row. The [parent's plan](../../order/PLAN.md) gives the known-permutation derivation and first-hitting prior. The tests here concern changes to the reveal policy. For normalized guide rates wᵢ/W, W=Σwᵢ and wᵢ in [0,1], an independent event clock with total intensity m/t retains the original event times. A fresh state-dependent draw of positions is required. The resulting mark path generally differs from uniform ordering. If actual rates are wᵢ/t instead, an exponential race gives both the correct position and the appropriate clock under constant weights between events. The shortlist laws below assume normalized guides with an independent clock. They provide no general deterministic argmax shortcut.

For any shared auxiliary randomness sampled independently of token outcomes, a conditional mark law can be verified against a conditional proposal using ordinary maximal coupling. New uniforms and auxiliary variables may be indexed by absolute event and candidate number to avoid reuse bias. Given a fixed tape, a proposal remains a known conditional law on every tentative state. The target mark changes on different paths and must be recomputed. Speculative suffixes must use future-independent scheduling assumptions. The results below are diagnostics on directly sampled or fixed states, with no full-wave simulation.

## Sparse controls

Draw independent Eᵢ∼Exp(1). Reveal key order first and inspect wᵢ in that order. Stop as soon as an unseen key cannot beat the best measured Eᵢ/wᵢ. This follows [A* sampling](https://proceedings.neurips.cc/paper_files/paper/2014/file/309fee4e541e51de2e41f21bebb342aa-Paper.pdf) style bounds. The selected position has probability wᵢ/W. Position i is inspected with probability 1/(1+W−wᵢ), by conditioning on Eᵢ and requiring Eⱼ≥wⱼEᵢ for all j≠i. A stale guide v sharing those keys yields common-winner mass at i equal to 1/Σⱼ max(wⱼ/wᵢ,vⱼ/vᵢ). Multiply by conditional token overlap and sum for a one-step agreement control.

Suppose the first R keys' identities H are available in a batch. The next key τ bounds all remaining candidates. One extension hides permutation of the sorted keys within H. If both target and stale proposals have a winner before τ, condition on that joint event, otherwise expose all keys and use the original winner. To count assignments making i with key eₖ the target winner at time t=eₖ/wᵢ≤τ, require every other candidate j to receive a key above twⱼ. To subtract assignments where stale certification fails, require eₖ>τvᵢ and every other key to exceed max(twⱼ,τvⱼ). The admissible sets are nested. Sort by number of eligible keys and multiply those counts less the number already assigned. This computes both conditional categorical laws and preserves all common-mass matches. [Counts and verification](ferrers.cc) match exhaustive enumeration over 1,773,900 assignments in [ferrers.py](ferrers.py).

The second extension hides all key values and reveals only H. Equivalently perform ordinary uniform-label rejection with replacement and weight w. The first R distinct labels of its underlying infinite proposal tape form uniform H. Integrate out all repeated failures of already seen labels S⊆H. With D=m−|S|+Σᵢ∈S wᵢ, immediately choose any seen i with probability wᵢ/D. Otherwise reveal the next j uniformly among H minus S, accepting it with probability wⱼ or entering S plus j. If all H were seen and the next label is outside, use the exact fallback. This forced first outside attempt chooses j uniformly outside H. After its failure restart ordinary rejection. Hence the fallback conditional probability at i is

    1[i outside H] wᵢ/(m−R) + (1−mean outside weight) wᵢ/W.

The chance f of fallback and successful conditional probabilities need only H. Dynamic programming takes O(R 2ᴿ) scalar work. The implementation computes the fallback law always to evaluate expectations, and charges dense remaining projections only for the f fraction of trials requiring it. A common uniform selects success versus fallback for the two distributions. Within the resulting gates compare using maximal position coupling followed by maximal token coupling or full joint position-token overlap. [Independent enumeration](marginal.py) checks 1,239 model and R combinations and 4,311 exact subset calculations against [the DP](marginal.cc), including zero and unit weights. Full joint is materially stronger in some cases.

In one physically plausible projection strategy, the first R active candidate labels after j tentative events of a wave lie among the first R+j original ranks, since no more than j positions have been removed. At most this many stale hidden rows per event need be gathered before drafting. This is an upper envelope for the first distinct subset law and the sorted-key strategy. A projection-count reduction must still cover sparse gathers, possible extra vocabulary passes and model errors due to shape-dependent rounding.

## Max-probability confidence screens

```sh
sh panel.sh
sh save.sh
sh validate.sh
sh cpu.sh ferrers.py 192 3 05673124 2 4 8 > eligible.csv
sh cpu.sh ferrers.py 128 2 0567 16 > top16.csv
sh cpu.sh marginal.py 512 2 05673124 2 4 8 > mix.csv
python3 reduce.py > summary.txt
python3 eligible_summary.py eligible.csv > eligible.txt
python3 mix_summary.py mix.csv > mix.txt
sh joint.sh
```

Use IDs 0–7 in [panel.sh](panel.sh), one trajectory per setting, with stale proposal equal to predictions from one or four true reveals earlier, restricted to masks still active. The position weight is max token probability for conf, its square root for sqrt, 0.125+0.875 times max for floor and exp(5(max−1)) for soft. The token mark at a chosen position is a fresh model draw. EOS is allowed, mask is excluded. No decoded text is saved. [Screens](summary.txt) include ideal exponential search and a cheap with-replacement candidate bucket. The latter counts attempts, allows duplicate positions, ignores cross-bucket recovery and is a lower agreement control. [Assignment results](eligible.txt) are small gains over shared exponentials. [DP two-stage results](mix.txt) can regress. [Joint results](joint.txt) use an exact likelihood-ratio CDF for each position to evaluate categorical overlap without further Monte Carlo on tokens. Only the subset H is sampled, 512 trials per state, every sixth state. The conditions are trajectory-specific and not independent workload samples.

Length 128 code, age one, m=58 on average. Deterministic common exponential winner with token verification gives 84.44% acceptance. The R=8 hidden subset DP gives 85.35% for position then token and 88.10% for the joint law. Dense joint gives 89.43%. Expected target projections 14.78, stale projections 15.17 including a dense rerun of missing rows on fallback. At age four 64.99% becomes 70.94% vs dense 74.11%. The MC standard error in [joint.txt](joint.txt) measures only simulated subset variation at these states.

## Sampled-token confidence

[A Tale of Two Temperatures](https://arxiv.org/html/2604.09921v1) §3.2 and algorithm 2 motivate a stronger target. For each eligible position i sample Yᵢ independently from sᵢ=softmax(logitsᵢ/0.8). Set wᵢ(v)=softmax(logitsᵢ)[v], using the sampled value rather than the maximum. Reveal one position with conditional probability wᵢ(Yᵢ)/Σⱼ wⱼ(Yⱼ) and emit that same sampled token. All logits exclude mask. This is the K=1 special case of weighted sampling without replacement. Treating the values as fixed allows the exponential and hidden-set methods above. Stale and current latent draws are coupled by independent maximal coupling at every position.

[Free-running diagnostic](tlc.txt), one seed per trajectory. The direct sparse expected projection count ranges from 1.51 to 3.08 for a single reveal on age-one states. For selecting multiple positions from the same state, inspect candidates until the Kth best race is certified. [Diversity diagnostics](diversity.txt) list seed, generated length, largest token frequency, EOS count and distinct unigram, bigram and four-gram fractions. Unique four-gram ratios are only 13–32%, motivating the fixed passages below. Numbers are per-state expectations across selected events, not throughput. No model response is preserved or shown.

## Integrating candidate tokens and order

Instead of fixing every sampled token before computing the proposal law, draw B iid tentative label indices uniformly with replacement, independent of Y. Their multiplicities nᵢ define a sparse batch. Given Y, ordinary rejection uses each indexed position i with probability wᵢ(Yᵢ). If no trial succeeds, a new iid stream eventually returns a position from the correct weighted categorical. Crucially, on this fallback the conditional Y law at a queried position must be tilted by (1−wᵢ)ⁿⁱ, where the exponent denotes nᵢ. Independent factors preserve conditional independence. A fresh unconditional draw is generally biased.

Given only the multiplicities, trial order is uniform. Conditional on realized successes the first success is a uniform member of them. Integrating the inverse success count via 1/(k+1)=∫₀¹ tᵏ dt gives the unconditional success mass for mark (i,v)

    Aᵢ(v)=nᵢ sᵢ(v) wᵢ(v) ∫₀¹ hᵢ(v,t)^(nᵢ−1) ∏_{j≠i} E_s[hⱼ(Yⱼ,t)^nⱼ] dt,
    hᵢ(v,t)=1−wᵢ(v)+t wᵢ(v).

The integral is polynomial of degree B−1 and needs ceil(B/2) Gauss-Legendre nodes over real arithmetic. Fail probability is f=∏ᵢ E_s[(1−wᵢ(Yᵢ))^nᵢ]. The sum of A over all queried positions and tokens is 1−f. For nᵢ=1 the conditional emitted token law has inverse temperature 1/0.8+1, with no scalar correction depending on token. More generally nᵢ power moments suffice per position. After forming scalar coefficients this costs O(BV+B³) arithmetic for vocabulary V, plus the dense fallback probability. An ordered control retains the original trial order and integrates probabilities of first success using prefix counts and the same moments.

On both sides of verification use the same candidate counts and gate uniform. On success use A/(1−f), allowing maximal joint position-token coupling. On failure use the independently tilted token law and the original normalized position selection over those latent tokens. If both sides fail, use maximal coupling of these tilted token laws per label. If one fails, integrate the success law against the other's fixed latent token-position distribution. The fallback confidence vectors and all other fresh randomness, including conditional draws used for coupling, must follow these laws. [Rational tests](atoms.txt) directly enumerate all Bernoulli trials and token vectors on 176 models, 1,240 candidate count vectors. All agree. Keeping the original token prior on the dense fallback breaks 175 models, and weighting candidate token mass by its own confidence without conditioning on other labels also breaks 175. These tests use positive token weights on support.

For multi-position selection with frozen predictions, an extra state update would be necessary. The successful quadrature node may be sampled conditional on (i,v). Conditional on the node, before the next selection each other label j has its old token prior multiplied by hⱼ(Yⱼ,t)^nⱼ and renormalized. This follows because the quadrature also integrates exactly for each fixed latent token vector. Repeating the selection would then keep the posterior needed by a without-replacement rule. [Rational checks](ordered_pair.txt) compare this posterior update against direct enumeration of ordered pairs of distinct positions and the tokens they emit. Every tested case agreed on all events. The control that keeps the correct failed-batch posterior but restores the prior for remaining positions after a success disagreed on all 36 trials with B=2–4. At B=1 no other position was queried before a success, and all 12 cases still agreed. These use three positions with binary marks, rational probabilities in the open interval (0,1), and Simpson quadrature with three nodes, exact through degree 3. No K>2 or numerical GPU test of this marginalization is included.

## Fixed-state controls

[held.py](held.py) uses three independently written [fixed passages](prose.txt). With 128-token states, choose a deterministic random permutation per text of positions other than BOS. Hide the first m in the permutation for the current context and m+age for the stale one. Restrict to m eligible positions for both. Each state has 1,024 Monte Carlo draws of ordered candidate labels, original token vectors and tilted fallback vectors. Integrate over gates and conditional position couplings exactly. Success-success overlap is estimated from first-success importance weights at the pre-sampled tokens, symmetrized over the old and new sides. Logged errors describe the simulation conditional on three passages. The passages do not represent independent corpus-level replication.

[Matched control](matched.txt) reveals the original token vectors first, then integrates only order. [Ordered alternative](ordered.txt) reveals the candidate order and integrates token values. With m=64, age four, B=8, common races give 76.74% agreement, revealed-token 78.01%, ordered 78.44%, both integrations 79.83% and dense latent coupling 81.69%. Simulated projection counts are 9.71 current and 10.79 stale, compared to 64 for dense and 2.89 ideal serial current projections for the race. At B=16 agreement becomes 81.73% vs 79.37% ordered. The dense latent coupling is itself a lower bound on the best possible marginal coupling. The integrated method does not dominate every alternative in projected work or measured time.

```sh
python3 atoms.py > atoms.txt
python3 ordered_pair.py > ordered_pair.txt
sh runner.sh tlc.py > tlc.csv 2> diversity.txt
python3 tlc_summary.py tlc.csv > tlc.txt
sh held.sh
sh runner.sh held.py 1024 012 order > ordered.csv
python3 held_summary.py ordered.csv > ordered.txt
```

[FEROM Appendix C](https://arxiv.org/html/2611.10369v1) uses all competing positions' confidence CDFs to integrate uncertain candidates under hard top-K commitment. The present polynomial is for stochastic weighted position selection and sparse iid candidate labels. The ordinary rejection argument and the underlying order are existing techniques. No exhaustive priority or cost claim.

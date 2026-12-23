# A finite, deterministic product-maximal coupling

Proposed 23 December 2026 11:45 UTC. This is an implementation hypothesis. The existence of simultaneous maximal couplings is known from [Sharpe's exchange argument](https://masharpe.wordpress.com/2024/09/23/general-lemma-for-simultaneously-maximal-coupling/). The unresolved question is whether the following deterministic integer representation is known and useful for measurable decoding gains.

## Ranked samples

Let each categorical distribution be integer ticket counts adding to T on either side. Different heads can have different totals. A source sample from q is an equiprobable pair (x,u), where 0 ≤ u < q(x). Ordinary inverse CDF sampling already gives that conditional rank by subtracting the lower CDF endpoint from the drawn integer. An independent tuple of samples has rank uniform in [0, ∏ᵢ qᵢ(xᵢ)) via mixed-radix packing. For an observed x lacking such a rank one needs a fresh uniform conditional integer. Reusing a rank biased by an earlier decision is unsafe.

The target object is a bijection of source tickets onto target tickets. For every tuple x all ranks below min(q(x),p(x)) map identically to (x,u). Therefore equal tuples have maximum mass. Each prescribed descendant subtree also has maximum equality mass. Importantly, a child projection preserves the direct child **token-pair counts** after multiplying by the other child's total. A projected pair of hidden child ranks need not be the same rank pair as in the standalone child construction.

## Construction

At a leaf keep common ranks. Concatenate source excess ranks over a fixed ordering of categories and do the same for target excess ranks. Map equal indices in these equal-length lists and restore the target rank by adding the destination's common count. A fixed permutation, for example a circular shift independent of the input ticket, works as well.

Induct at a node with left and right children. For a tuple x let c₁,c₂ be the common counts within each child, and let s₁,s₂ denote either both source or both target counts. Within that side's x cell order tickets in these four blocks. Within a rectangle use the right coordinate as the fast digit. Ignore empty rectangles.

| block | left ranks | right ranks |
|---|---|---|
| 00 | [0,c₁) | [0,c₂) |
| 10 | [c₁,s₁) | [0,c₂) |
| 01 | [0,c₁) | [c₂,s₂) |
| 11 | [c₁,s₁) | [c₂,s₂) |

Let F be the preliminary product bijection that decodes a **source** rank into two ranks, applies both child maps and encodes the result as a **target** rank. This already fixes every 00 ticket. Let D=c₁c₂. The extra common tickets C at a node are the integer interval [D,min(q₁q₂,p₁p₂)) for each x. Such a ticket exists only for opposite strict signs, say q₁>p₁ and q₂<p₂. At that x every extra source ticket sits in block 10 and every extra target ticket sits in block 01.

Fix every C ticket by identity. Whenever a remaining source ticket reaches a target in C via F, apply F a second time using that exact tuple and rank as a **source**. This is possible since the rank is below both counts. Each such splice skips one extra common ticket. In the example, the first edge entered from a pair with two source-surplus children, changing only the right child. The second edge leaves to a pair with two target-surplus children, changing only the left child. Thus the second endpoint cannot be in C. In particular the number of splices needed for any given call at a node is at most one.

This is a bijection because the affected paths have distinct source and target tickets. It fixes exactly the common interval. Before a splice the two token pairs are (a,b′)→(a,b) and (a,b)→(a′,b). Afterwards they are (a,b′)→(a′,b) and (a,b)→(a,b). Both left and right child pair multisets are unchanged, proving the descendant property. Reverse source and target, also inverting the optional leaf permutation, to recover every input ticket.

Each splice invokes at most one new non-identity child call, since the other child was changed on the first edge and will be on its target-surplus side during the second. A child with rank below its common count exits immediately. Thus the count of nontrivial calls is linear in the number of leaves. This is a count of variable-width arithmetic operations. It does not establish linear bit complexity. For eight 24-bit ticket fields a product can equal 2^192 and needs 193 bits in the fully deterministic case.

## Experimental scope

Run `python3 -B exact.py` for the small full ticket enumerations in `exact.csv`. All 93,876 source tickets in 1,325 models passed forward and reverse checks, full target coverage, every common rank fixed, unaffected descendant pair counts, and equality of nontrivial leaf calls and actual changed leaves. The cases combine all binary leaf laws of width two and three for T=3 and T=2 respectively, plus random balanced and skew ternary products through eight heads, including zeros. These checks exercise 9,708 splices.

This concerns one-step exact transport. Existing floating GPU data used separately sampled coins. Extending ranked samples to refreshed untested proposals requires that the retained ranks remain hidden and conditionally uniform. If decisions consult the discarded suffix, that property needs a separate argument.

### Timed protocol locked before the first launch

Use `sh rankbench.sh` after constructing the cached inputs and rebuilding work/live.dylib from live.cc. Test 12 lanes 18 through 29 at t=16, for both complete vocabulary and top 50 with threshold ties. Warmup checks use lane 17. Each arm emits 32 codebook vectors per lane. Initial target KV is amortized and identical across arms. Float16 model on Apple M5, MLX 0.32.1, fixed 64 KV positions; time input construction, deck creation, sampling, model calls, outputs copied back, and checked scheduling. AR returns each ID held until the final copy. Each GPU pass emits an independently drawn suffix when specified or recouples only uninspected ranks.

The primary fixed-width four-row verifier is joint rank transport with per-head bijective refresh. Controls include independent transport specialized to omit the wide tree, a refresh by drawing all suffix positions anew, a synchronization after every call, and seven autonomous autoregressive schedules. The matched numerical target is AR2 in one-, four- and full-sequence launch groups plus direct nonmaterialized CDF selection in groups of four. AR1 and its variants use a slightly different matrix reduction, quantified separately. Compare paired log-duration ratios on identical prompts and report all schedules, including the fastest panel-wide mean per mode. No speed inference from a chosen subset of arms. The displayed exploratory 95% t intervals use 11 degrees of freedom and assume independent lanes. Thermal drift, other users, policy selection and a single machine/model limit generalization. These are repeated short histories, with no user prompts or waveform outputs.

### Probability and causality

Every vocabulary probability is declared by the code in ticketlaw.py. After masking below the optional 50th score, exponentials relative to the row maximum are scaled by 2^19 and rounded to integers. Prefixes fit in signed 31 bits because 2048 × 2^19 = 2^30. Each cumulative endpoint is rescaled directly by 2^24 using an unsigned 64-bit numerator, rounding half upward. Entries outside the retained set have zero mass even with ties. The AR fast path uses the exact inequality for a CDF crossing, avoiding construction of unused endpoints. This numerical target differs from an ideal real softmax and from the older floating verifier's law.

Per absolute position, condition on the random histories at all strictly earlier positions. No slot at position j enters any prior position's target law, verification decision, gate or width. Thus the input proposal at j remains a vector of independent uniform CDF tickets given that history. Every refresh of an untested slot is either a new independent draw or a bijection of its tickets to the updated marginal. In particular, the leaf residual rotation may be fixed conditionally on its random shift, which is independent of the ticket being transported. Unused future slot states can depend on j, so do not condition on them while verifying j. When a correction occurs at j its own ticket is consumed, and no subsequent proposal can reuse its latent rank as if unobserved. Full-accept and correction outputs discard all ranks committed at that position. The schedule only uses committed position counts, never a prediction from a later slot. The bookkeeping reports invalid ranks, hardware failure or tick counts but never gates on their observed values. No cross-time block verifier is assumed here.

### Eight-head run on Apple M5

The same seven-limb implementation in [rank.inc](rank.inc) matched the Python oracle for [4,096 C++](ranktest.csv) and [512 GPU](integer.csv) transport records. Both tests saw 45 traversal iterations at most with a hard cap of 57. Run `sh ranktest.sh`, `sh metal.sh integer.py 128` and `sh metal.sh ticketlaw.py`. [The score check](ticketlaw.csv) saw no out-of-support selections, no CDF or KV differences between width two and four, and mean per-head total variation from the corresponding floating scores at most 0.000037. Width one had different scores. The [independent small chain tests](../../literature/ranked/chain.csv) address suffix reuse across multiple rounds. Each timed script first replays a separate warm history against all active integer ranks and committed width-two outputs.

A continuation emits 32 vectors. The observed paired log ratios below compare with joint transport and per-head refresh. A ratio above one indicates faster joint transport. Intervals are exploratory.

| Support | Control | Calls | ms per vector | Duration ratio | 95% interval | Wins |
|---|---|---:|---:|---:|---:|---:|
| All | Joint | 22.75 | 4.454 | 1 | — | — |
| All | AR2 grouped 4 | 32 | 5.799 | 1.314 | [1.200,1.439] | 11/12 |
| All | Independent | 26.25 | 5.055 | 1.140 | [1.045,1.244] | 11/12 |
| All | Joint with fresh suffix | 24.08 | 4.735 | 1.068 | [1.005,1.135] | 10/12 |
| All | Joint synchronized | 22.75 | 4.705 | 1.058 | [1.031,1.086] | 11/12 |
| Top 50 | Joint | 27.25 | 6.115 | 1 | — | — |
| Top 50 | AR2 | 32 | 6.330 | 1.042 | [0.943,1.151] | 7/12 |
| Top 50 | Independent | 28.08 | 6.141 | 1.007 | [0.906,1.119] | 5/12 |
| Top 50 | Joint with fresh suffix | 28.00 | 6.229 | 1.023 | [0.917,1.141] | 6/12 |

The AR entries shown have the lowest observed matching mean. [Full scores](ranked_means.csv) and [top 50 scores](ranked50_means.csv) include all schedules. The advantage over independent refresh is smaller than the comparison against AR. Top 50 does not carry a positive performance finding. Time includes the attempted suffix work at the right boundary. These timings exclude common initialization and have not measured whole-service speed. Other approaches may improve on independent verification or match the joint verifier.

# Independent horizon audit

At a fixed known fetch address, observe the **current** longest-bank output and one output after each common binary input. Count appended bits, excluding the initial observation. The initial state is any reachable [64-bit code](../minimal/README.md). Inputs below are numbered from zero in chronological order. We consider exact outputs and include even the first key. The arguments use the [native fold](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/TagePredictor.sv#L54-L81) and the [encoding invariant](../encoding/invariant.sv).

| Observation | Shortest single run, preset or adaptive | Minimum number of preset runs under a length cap |
|---|---:|---|
| Eight row bits and nine tag bits | 47 | No solution through 44, then 4,096 at 45, 2,048 at 46, one at 47 or longer |
| All eight row bits | 56 | One at 56 or longer |
| Row bits 0 and 7 | No single run | 4,096 at 126, impossible below 126 |

A family of runs assumes a fresh copy of the **same unknown state** for each word. The shortest single-run lengths hold even when an input depends on the keys already observed. These numbers describe distinguishability. They give no minimum history for good predictions or for a target error rate.

## Equal keys constrain every update

Let D be the XOR of two encoded words. K(D) consists of the row and tag differences. Let S shift towards larger indices with zero inserted at position zero. Under a common input, the next difference is S(D) XOR a correction confined to the highest byte. Call the byte R. This describes arbitrary nonlinear corrections, even when one machine is a plain shift register.

If K(D) vanishes, the row of S(D) is e₀ D[63], where eᵢ is the unit vector at coordinate i. The tag of S(D) is (e₀ XOR e₁)(D[0] XOR D[63]). To see the wrap term, shift all adjacent pairs up one coordinate. Delete the old seam (63,0) at its rotated coordinate 1. The old pair (62,63) becomes (62,inserted zero), changing coordinate 0 by D[63]. The new first pair adds D[0] to coordinate 0.

The high byte maps bijectively to the row. Canceling the shifted row requires R = D[63] at byte bit zero and zero elsewhere. Absolute position 56 contributes e₁ XOR e₂ to the tag. The two tag vectors are independent. Therefore, given equal current keys,

**The next keys agree exactly when D[0] = D[63] = 0 and R = 0.**

The [SAT miter](step.sv) checks this biconditional for every 64-bit D and every byte R. It also checks injectivity of K on positions 1 through 16. The archived [run](step.log) used 1,677 variables and 4,414 clauses. The time-zero bit is essential. The top bit alone drops out of a literal shift, while the tag at position zero has two canceling contributions.

For n ≥ 1 equal transitions, D thus shifts literally and initially has support only on positions 1 through 63−n. At n = 47, injectivity leaves no nonzero D. This proves the [47-input assertion](../minimal/horizon.md) without a backward reconstruction. At 1 ≤ n ≤ 47 the *linear candidate space* has dimension 47−n. Its basis consists of Dⱼ for j = 1 through 47−n, each with ones at j through j+7 and j+9 through j+16. These differences have zero row and tag and distinct least positions. The equal-correction requirement must still hold along the chosen trajectory. Raw shift attains the entire space. In particular identical initial words with a raw and encoded updater can keep identical keys only while every applied correction is zero.

### Constructive trace check

The one-step calculation also applies to a single observed run with known addresses and inputs. Remove the address terms. Let I and T denote row and tag and use primes for the next observation. Form U = I′ XOR rot(I) XOR e₀ y and V = T′ XOR rot(T), rotating coordinates up by one within each field. For the native width the new bit y contributes twice at tag position 0 and cancels. Writing C for the actual correction byte, the shift gives U = C XOR e₀ h[63] and V = tag(C shifted left 56) XOR (e₀ XOR e₁)(h[0] XOR h[63]). Removing the tag of U shifted left 56 cancels C and adds (e₁ XOR e₂)h[63]. Thus V XOR tag(U shifted left 56) has bit 1 equal to the current h[0], bit 2 equal to h[63], bit 0 equal to their XOR, and all other bits zero. The applied correction byte is U XOR e₀ h[63]. The [checker](check.py) verifies the linear identity on all 73 basis vectors, treating the correction as arbitrary.

Recording the 47 outgoing high bits recovers original bits 63 down through 17 after accounting for previously recovered corrections. The first transition also gives original bit 0. The initial key determines the remaining 16 positions by rank. This is an offline consistency check for an uninterrupted sequence of known appends. Unknown restores, omitted updates, or missing address terms invalidate that reconstruction.

## Width generalization and adaptive lower bound

Take an even row width r ≥ 2, tag width s = r+1, and W ≥ 2r+2 a multiple of r but not of s. Fold each state bit into row j mod r. Fold cyclic adjacent XORs into tag j mod s. Both updates shift by one with the same new bit and may correct only the top r positions. Powers of two r and W meeting the size bound satisfy these conditions.

Set k = W mod s. The shifted tag of a null difference equals (e₀ XOR eₖ)D[0] XOR (eₖ₋₁ XOR eₖ)D[W−1], with subscripts cyclic. Row cancellation requires the only possible correction at W−r. Its tag is eₖ XOR eₖ₊₁. The resulting coefficients e₀ XOR eₖ and eₖ₋₁ XOR eₖ₊₁ are independent since k ≠ 0 and s ≥ 3. The same one-step criterion follows.

On positions 1 through 2r, a zero row forces two identical r-bit blocks. In s coordinates write v for the first block by residue, leaving one zero. Let P shift residues down by one. The second block contributes Pv before adjacent differencing. The combined tag is (I+P²)v over binary arithmetic. An odd s gives one orbit under P². Thus v must be constant, hence zero. The argument would fail for even s, and k=0 loses the seam test on the newest bit. For example r=8 and W=72 violates the latter condition. Arbitrary hash widths or a wider correction region require separate analysis.

Every word of length **L = W−2r−1** separates all states. Define Dⱼ generally with r consecutive ones starting at j and another r starting at j+s. Any untruncated Dⱼ with j ≥ 1 has zero key. A raw pair differing by D₁ survives L−1 steps regardless of input, so raw has the sharp bound even adaptively.

For a periodic encoder the same lower bound follows under two extra hypotheses. First, any word whose low W−r bits violate period p is reachable and literal, and an update whose shifted low W−r bits violate p applies no correction. Second, r+2 ≤ p ≤ 2r and W ≥ 2p+r. These conditions hold here with W=64, r=8, p=12. Define i=r+1 and a=p−i−1. Consider four initial states with only bit i+p set, optionally XORed with D₁, Dᵢ or both.

* All have opposite bits at i and i+p. D₁ touches neither and Dᵢ touches both. Until observation a the mismatch stays in the literal low region because i+p+a=2p−1. Both translated differences remain untruncated, so all four observations agree at every step regardless of the chosen inputs.
* Once the policy chooses input u[a], retain the two states with old bit i opposite it. Their difference is D₁. At step t from a+1 through L−1 the old bit is at i+t, opposite its period mate u[a] at i+t−p. The last such position is W−r−1. Both states remain literal. The translated D₁ still has zero key.

The native example hides the choice of bit 9 through the first two appends. Input u[2] determines which pair survives. Existence of this pair for every policy excludes adaptive identification in 46 steps.

## Row-only adaptive lower bound

The [row upper bound](../minimal/horizon.md) uses the recovered raw bit at position 56 and the bijection from the high byte to the row when the low 56 agree. For the converse, let Bⱼ have ones at j and j+8. Start with bit 17 set and optionally XOR any combination of B₀, B₁ and B₈. These eight states have the same row through step 11 because the mismatch at original positions 5 and 17 stays in the low 56 and no difference has shifted out.

After u[11] is chosen keep the pair satisfying h[1] ≠ u[10] and h[8] XOR h[0] = 1 XOR u[3] XOR u[11]. These two differ by B₀. At times 11 through 54 the mismatch at t+1 keeps both literal. At 55 this mismatch is at 56. If the low 56 are periodic, necessarily h[0] = u[11] and u[51] = u[3]. The imposed marker is then 1 XOR u[3], exactly the original h[8] shifted into position 63. The two rows still agree. Therefore no adaptive policy identifies every state in 55 steps.

## Full-key characterization with fresh copies

A continuation matching an old phase starts with h[11], h[10], …, h[0] and repeats. For t = 44, 45, 46 the low 56 of the shifted history are periodic only when the input is periodic and its first block matches respectively 12, 11, 10 surviving old bits. The unconstrained leading inputs are respectively none, u[0], or u[0] and u[1]. In a partial match of length 56 through 63 the top marker agrees with the literal shift exactly when original h[63−t] differs from h[51−t]. At these times every original bit used here was in the guaranteed literal region. The following arguments compare **states** under the hypothesis of equal keys. The one-step result forces their encoded difference to be the initial D shifted literally. If just one side changes its marker relative to literal shifting, that hypothesis fails.

### Maximum length 45

**Necessity.** For every oriented phase let A be its saturated periodic word, and B = A XOR D₁. B fails at position 12. Through step 43 it stays literal, and at 44 and 45 any short marker agrees with the literal shift because B differs from its template at the comparisons 19 versus 7 and 18 versus 6. A continuing forever has zero countdown. After a first break its matched length resets to 12 and cannot reach 56 before time 45. At time 45 a marker differing from the literal shift is possible only if the very first input breaks and every remaining input continues. This happens for exactly one 45-bit word, starting with the complement of A[11], then A[10] through A[0], and repeating that block. The marker changes because A[18] = A[6]. Every other word through 45 leaves the difference a shifted D₁ with zero key. The 4,096 phases demand different first blocks. This also rules out all families capped at 44.

**Sufficiency.** Apply all 4,096 periodic 45-bit words. A surviving difference must be D₁, D₂ or their XOR. In every case the low 11 bits differ. For each side choose its phase with u[0] complemented. At step 45 that side has a period mismatch exactly at 56 while the other side fails the low-56 test. Therefore each side must already have h[18] ≠ h[6]. Thus D[18] = D[6], leaving only D₂. Both original matched lengths are now at most 18. For each side use its uncomplemented phase. At step 44 that side reaches length 56 through 62 and the other is literal. This requires h[19] ≠ h[7] on both sides, contrary to D₂[19] ≠ D₂[7].

### Maximum length 46

**Necessity.** Choose any low 11 bits of A, choose bit 11 freely and set bits 12, 13 and 17 opposite their period mates. Set bits 18, 19 and 20 equal to their mates. Set B = A XOR D₁. Their initial lengths are 12 and 13. On B all comparisons 17 through 20 disagree with their mates, so every possible marker through time 46 is literal. On A only times 44 and 45 can change the top bit. Either time requires u[1] through u[11] to match A[10] down through A[0]. Thus a prescribed word can address only one of 2,048 requirements.

**Sufficiency.** Use the periodic 46-bit words with u[0] fixed to zero and all 2,048 choices for u[1] through u[11]. Only D₁ could survive. Both sides have the same relation between bits 17 and 5. If these bits agree, choose a word matching one side's low 10 bits and opposing its bit 10 at u[1]. That side has length 56 at step 46 and its marker changes, while the other side fails the low-56 check. If bits 17 and 5 differ, both initial lengths are at most 17. Choose the side where h[18] = h[6], which exists because D₁ differs at these positions. Match its low 11 bits. Regardless of bit 11, at step 45 this side has length 56 through 62 and its marker changes, while the other side is literal. Both cases contradict survival.

These are minimum cardinalities for a *maximum length* budget. No minimum aggregate-symbol claim for families mixing lengths 45 and 46 is needed. The [two-wire preset analysis](../minimal/preset.md) has a separate obstruction from countdowns 125 and 127. Its phase-prefix argument and low-bit masks check out. The 45-step full-key hard pairs depend instead on a marker that remains latent under every shorter test.

## Checks and architectural scope

Run `python3 -B check.py` here for the [proof inputs](step.ys), archived hashes, native null spaces, width grid, mask and adversary arithmetic. Run `python3 -B check.py --run` to repeat the SAT proof with YOSYS set to the pinned executable or with yowasp-yosys on PATH. The width grid checks 275 width combinations and 1,464 parameter triples. Phase enumeration checks witness constructions, not all state pairs. The proofs carry the universal quantifiers.

The architectural point is the cost of generating the specified observation stream in a standalone exact machine. A single full-key run can distinguish all reachable states in the same worst-case time as raw history, even though copying a state changes the minimum-length problem. The effect depends on the adjacent tag equation, its seam, and the correction region. A design can use different keys, supply evicted bits from another structure or restore checkpoints by shared replay. These alternatives fall outside the contract. The [prior review](../minimal/review.md) covers earlier finite-state methods and incremental predictors. This analysis supports a narrow implementation and verification result. Publication value depends on whether these constraints matter to a real predictor beyond the tested slice. Neither state distinguishability nor exact test lengths establish lower hardware cost, direction accuracy or clock performance.

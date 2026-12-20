# Fixed-width speculative history with a phase counter

**The narrow question is whether changing only the ten-bit history transition improves prediction with the same predictor tables and checkpoint width.** Existing work already counts runs, recognizes repeating global histories, puts multibit loop counts in history and combines phase with path. In the sources checked through December 2026 I found no exact match for the combination below. This is a scoped literature result, with no claim of exhaustive priority.

## Frozen E22 proposal

[E22 mode 5](../e22/advance.svh) preserves the four newest outcome bits exactly. A uniform low nibble also identifies the mode. On entry the upper six bits become zero. Continued uniformity increments that field modulo 64. Other transitions shift the entire state normally, including the first transition out of a run. The decision uses no PC, branch target or extra mode bit. The [fetch and recovery changes](../e22/patch.py) apply the same function to a saved state and an outcome.

After a real direction transition, a run of length L ≥ 4 has phase (L − 4) mod 64. Lengths 4 and 68 collide. A zero reset behaves like four previous zeroes at phase zero. On leaving the run, the first shift retains only five low phase bits. One more disappears at each subsequent ordinary shift. A new uniform suffix resets the field earlier. Mixed histories can therefore retain a previous run's duration while losing actual older outcomes. Four exact bits do not imply ten exact bits.

## Closest precedents and discriminators

| Source | Overlap | What to test |
|---|---|---|
| [Srinivasan et al., Neuro-PPM, pp. 5, 9](https://jilp.org/vol9/v9paper8.pdf#page=5) | Global and per-branch run-length encodings replace bit histories with sequences of counters before hashing. Their global RLE gain concentrated in two CBP-2 programs. | A compact two-run code, an always-active phase field and concentration by program and run length. A broad claim to introducing RLE into branch prediction fails. |
| [US5875325A, Fig. 3](https://patents.google.com/patent/US5875325A/en) and [US6766443B2, Fig. 5](https://patents.google.com/patent/US6766443B2/en) | The first counts like outcomes in groups of a longer history for indexing. The second uses a compression counter to skip shifts for successive fetch groups without taken branches and handles speculative repair. | Compare a folded longer raw history and a skip-shift control. Account separately for maintained history and index widths. |
| [US8904155B2, Figs. 3–4](https://patents.google.com/patent/US8904155B2/en) | Strongest overlap for inserting multibit loop length into a branch history register. Identifies a loop-ending instruction, counts iterations in separate state, writes a count or bucket when the loop ends. | Separate the benefit of indexing every in-run prediction from that of carrying phase through the exit. E22 classifies the global outcome suffix regardless of loop structure. |
| [US8578141B2](https://patents.google.com/patent/US8578141B2/en) and [US20060095749A1](https://patents.google.com/patent/US20060095749A1/en) | The former checks a global repeating pattern for loop lock. The latter recognizes overlength periodic outcomes with an extended register and pattern cache. | Report detection coverage, periodic runs and failed detections. Period detection alone is prior art. E22's frozen setting recognizes only uniform suffixes. |
| [US20180349144A1, Figs. 5–7](https://patents.google.com/patent/US20180349144A1/en) | Freezes loop-entry history and associates it with current and common exit iteration counts in secondary tables. | Include loops whose variable trip counts depend on earlier context. Resetting the prefix may actively harm those cases. |
| [IMLI §4](https://class.ece.iastate.edu/tyagi/cpre581/papers/Micro15InnerMostLoop.pdf#page=6), [Seznec 2025 §3.1.2](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/cbp2025-final37-Seznec.pdf#page=3), [Jiménez 2025 p. 2](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/cbp2025-final53-Jimenez.pdf#page=2) | IMLI indexes by inferred iteration. BrIMLI and TaIMLI track backward-taken regions by branch or target. Jiménez includes forward exit behavior. | Compare direction-only phase with PC or target aware iteration counting and a constant-trip loop adjunct. Distinguish counters that require extra metadata. |
| [Koizumi et al., MORSL, 2026, p. 3](https://archive.org/download/cbp-ng_proceedings/Koizumi_et_al-paper.pdf#page=3) and [EV8 §5.1](https://pages.cs.wisc.edu/~markhill/restricted/isca2002_branchpred.pdf#page=5) | MORSL combines BrIMLI with path history in a tagged corrector. EV8 compresses a fetch block into a single history update. | Log the actual history-update stream. The sequence visible to a speculative multi-lane frontend can differ from retired conditional outcomes. |

Search covered indexed scholarly papers, [CBP 2025](https://ericrotenberg.wordpress.ncsu.edu/cbp2025/), the seven linked [CBP-NG 2026 papers](https://cbp-ng.bpchamp.com/program) and technical disclosures around BHR saturation, pattern detection, loop counts, history compression, shift suppression and speculative restoration. Patent records here describe architecture, without any legal assessment.

## Sensitivity of the development result

I regrouped the four existing [E21 screens](../e21/score.py) by program, using compact TAGE with k = 4 and uniform suffixes. Each entry is the change in misses per thousand instructions, averaged equally over programs after averaging layouts. Negative values favor the first method. Program exclusions are post hoc sensitivity checks. All eleven remain in the main comparison.

| Comparison | Immediate | 16 instructions |
|---|---:|---:|
| Modulo versus raw ten | −0.614 | −0.629 |
| Same, excluding matmult-int | −0.259 | −0.274 |
| Same, excluding matmult-int and edn | −0.029 | −0.044 |
| Saturation versus raw ten | −0.587 | −0.592 |
| Modulo versus saturation | −0.028 | −0.036 |
| Raw thirty versus modulo | −1.077 | −1.046 |
| Same, excluding ud and slre | +0.051 | +0.088 |

Most of the observed benefit survives replacing wraparound with saturation. Two programs account for much of the advantage of each history representation. Report per-program results and the independent cohort before generalizing.

## Tests that can defeat the claim

1. **Modulo versus saturation.** On any fixed update stream, modes 1 and 5 must match up to the first run of 68 equal outcomes, or 64 initial zeroes. Count wraps and verify bit-identical behavior in their absence. When identical, attribute a gain over raw shifting to their shared transition.
2. **Phase versus lost context.** Cross modulo and saturation with ordinary exit shifting versus reconstructed exit. Modes 1 and 2 already pair saturation with the two exits. The missing comparator applies mode 2's exit to mode 5's modulo counter. At lengths 4–8, replicating the repeated bit across nine positions invents older history. Report this case separately. Use mode 3 to test whether simply discarding the prefix suffices.
3. **Phase versus collisions.** On a fixed stream, retain each updater's PC and original history. Compare private per-PC counters with the hashed table, several prespecified PC hash mappings and layouts. A permutation of the 64 phases at lookup alone preserves full-key information and changes mapping. Check which bits each [tagged bank](../compact/tage.hpp) actually uses. The two-bit history key stays identical, while a five-bit key sees phase parity during a run. A benefit that vanishes under remapping cannot establish a general phase advantage.
4. **Source of savings.** Pair corrections and regressions inside runs, on the first five predictions following an exit while phase can persist, and elsewhere. Partition by loop backedge, run length, branch PC and program. Compare raw 10, wider raw history, packed RLE, fixed split and loop adjunct. Keep [E21's development search](../e21/README.md) distinct from blind evaluation. Check the gain after removing the best program.
5. **Hardware and recovery.** Exhaust all 2,048 single-outcome transitions and legal two-lane sequences against a reference. Check repair restores the saved pre-branch state and advances exactly once with the actual outcome. Measure the detect, increment and mux path, including dependent lane updates. [E22's tables](../e22/direction.cpp) currently use C++ calls. Equal logical width alone gives no full-predictor timing or area result.

## Optional diagnostic with exact recovery of nine recent outcomes

This separate proposal leaves frozen E22 unchanged. It tests whether keeping more recent context matters. For a six-bit uniform suffix, use its implied ten-bit repetition R. A mixed suffix uses raw shifting. For a matching suffix of length 6–9, preserve the nine newest raw outcomes and force bit 9 opposite R[9]. At length L ≥ 10 store R XOR ((17 − min(L,17)) << 6). The state contains the entire discriminator. A matching suffix with bit 9 equal to R[9] means a long run, so the true last nine bits equal R[8:0]. Otherwise they equal the stored low nine bits. An exit therefore restores all ten true bits in one shift. The two fully saturated codes are ordinary all-zero and all-one words.

For a fixed six-bit suffix, the 16 available upper codes cover four possible retained prefixes at length 6, two at 7, one at 8, and nine ages from 9 through 17+. This exhausts the codes while preserving the last nine outcomes. Periods two and three can use the same rule by extending the shortest matching six-bit template backward to form R.

I checked the mathematical transition in memory for every 17-bit raw history and each next outcome, separately admitting periods up to one, two and three. All 1,024 states and 2,048 edges occurred in each case. The last-nine decoder, complemented-input symmetry, exact exit and direct re-encoding after one step agreed in every case. This check covers the optional encoding only. No implementation, performance or timing claim follows.

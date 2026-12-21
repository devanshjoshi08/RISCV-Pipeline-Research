# Research decision record

**Keep the encoding and evidence. Stop advancing this version as a faster processor.** The strongest defensible result is a precise boundary between what a fixed-width history can represent, what a folded predictor can distinguish and what the speculative core actually observes. A case for general performance remains unestablished. Writing is on hold.

## Decision after testing short history and delayed credit

The [short-window study](cross/README.md) extended the SoomRV evaluation to 68 RV32 applications. On six preselected longer programs, the new equality flag saved 0.04735% cycles against a matching exit-only loop predictor. Three gained and three lost. The body advantage over simply looking one bit farther back falls to 0.000085% without Quadsort. The first 45 regress against both. None of the [cheaper placements or two-flag controls](cross/robust/README.md) passed the joint comparison across cohorts.

**Stop treating finer history labels as sufficient evidence.** A [realizable counterexample](cross/cycles/README.md) shows unbounded accumulated adaptive losses per constructed period even when static error falls. Longer banks mask that example in serialized TAGE. A [separate intervention](cross/first/README.md) reverses the ordering in a real application by suppressing one delayed update per arm. The [wire classification](cross/inverse/README.md) and these limitations are useful research results. Broad priority is unsupported, the full system clock is unknown and every slow view of the twelve routed logic slices fails timing. Keep the archive, decline a speed claim and investigate provider retention before considering further encodings.

## Decision after the second out-of-order core

**Keep the manuscript gate closed.** [The SoomRV study](second/README.md) now includes native TAGE, a guarded learned loop predictor, 17 additional RV32 applications, a preselected second round of confirmation and new fixed-width key repairs. The primary improvement is too small to tolerate a 0.018% clock-period increase. Ordinary exit-only prediction beats it on the last eight. A simpler fixed remap reproduces the sign of the small matched benefit.

The [row-preserving design rule](second/independent/TAG_BOUND.md), [sequential key horizons](second/mincheck/README.md) and [indirect effects](second/fastlz/README.md) are reproducible. The closest [prior art](second/review/SPREAD.md) narrows any novelty claim. The [observed training stream](second/census/README.md) contains no reduction in within-address eligible static minority counts from either optimal repair over literal. This is direct evidence against using exact utilization as a performance proxy.

A different paper could test when folded-history information is useful in a live speculative predictor. That would require a decision to prioritize characterization, proof and counterexamples over a demonstrated speedup. For the existing performance target, first screen genuinely independent long-running inputs for a measurable conflict cost at a competitive predictor. Keep the evaluation split independent of that screen. Do not keep choosing among equivalent masks on these programs. The current results warrant neither general novelty nor processor speed claims.

## What survived on RSD

1. A nonempty compatible family of periods can share a countdown in one 30-bit word. With 22 literal recent bits or exact raw recovery outside matching classes, the maximum common capped period length is 157. The updater retains 29 recent inputs, including after an exit. This is a property of the actual input stream and unlimited older zeros at reset. It is neither an actual trip counter nor a statement of recovery of every retired outcome. [The proof](theory/README.md) and [alternative reset](referee/finite.md) cover separate contracts.
2. At the fixed long-bank fold, exact distinction of warmed same-phase one-flip episodes has a rank and exclusion criterion. At least five linear columns must change, or six if each input is wired into exactly one XOR. Both corrected constructions pass every covered case. The first attempted five-wire map failed at length 93. [Independent argument and cases](referee/readout.md).
3. These conditions are not sufficient for better prediction. In the controlled RSD cases, P12 corrected many episode ends but made more body mistakes. In real traces no exact single-bit repair witness occurred inside its own episode among 28,870 eligible exits. General raw-state ambiguity is much more common. [Real incidence](natural/README.md) and [controlled cases](in_core/README.md).

## What prevents a speed claim

- The [frozen RSD transfer](run/summary.csv) shows 10 losses out of 11 in cycles for P12 against raw. Removing any one program leaves the mean unfavorable. Removing setup and verification from the *miss* count still leaves 264 more kernel errors. Adding P12 to a three-way loop predictor harms the new set by 0.294%. Its 0.040% improvement on a different four-way control changes sign on single-program removal.
- Holding execution fixed saves 276 or 533 misses depending on which table steers. Independent execution reverses the direction. The [trajectory decomposition](referee/shadow.md) is sensitive to anagram. On the 986 new-program exits with same-PC contradictory outcomes and identical raw words on a correct trace, the expected gain of 560 misses shrinks to 53 in RSD. Only 271 pairs retain the raw ambiguity and coded separation across actual runs. Of these, the net gain is one. This rules out a simple claim that the trace benefit carries through unchanged.
- The [wiring repair](parity/paired.csv) plus encoding appears 0.311% faster than the original raw baseline. Rewiring raw alone saves 0.367%, leaving the encoded version 0.056% worse against its proper control. The [full period family](union/README.md) is essentially tied with the three-way loop comparator, while raising the longest pre-layout estimate by about 27%.
- The [published corrector](cbp/README.md) regresses by 0.0665% with P12. A changed iteration reset policy reverses the cycle result but adds unbounded target state to both arms and still increases misses. No high-end portability claim follows.
- The typical internal-path change alone would consume the P12 cycle gain even on development programs if that path set the clock. The system critical path is unknown. Area and delay were assessed for the predictor and integration slice, not the entire core. A complete [physical signoff](physical/README.md) is unavailable.

## Follow-up decision after another eight programs

The [updated dashboard](DASHBOARD.md) and [full comparison](admission/README.md) supersede the performance assessment on the original 37 programs alone. The new case is stronger evidence that the encoding does something useful. It also illustrates a real reason that cycle improvements can disappear or be overstated. The judgment on submission is unchanged.

- The equal-budget direct rule reduced cycles by 0.297% against raw history with that rule and the three-way loop learner, but took 1.121% more than the same raw learner left alone. The apparent advantage depends on weakening the comparator. An exact conflict trace defeats learning, and the fallback fails the competitive comparison.
- Across the last eight programs the unmodified compact variant saves 3,322 direction errors but spends 14,424 additional cycles. Excluding the decoder leaves 24 more errors and 3,007 more cycles. Counting only kernel misses gives the same qualitative concentration.
- In the [decoder intervention](admission/memory/README.md), a single memory-table write can reverse the sign of a 30-bit history comparison. The three-way learner's native cycle advantage shrinks from 7.39% to about 0.26% under common index policies. The comparison remains informative as an observation about the combined processor, but attributes too much to branch accuracy alone. The controls diagnose the difference retrospectively.

## Earlier recommendation after RSD

A theory and measurement direction could ask when correct-path prediction experiments reverse on a live speculative core. Its strongest artifacts are the exact state and downstream readout bounds, the passive-observer experiment, the real period-six witness and the controlled memory intervention. It would need a genuinely independent implementation or second out-of-order front end to test external validity. The [priority review](PRIOR.md) supports a narrow candidate distinction, not universal novelty.

If performance remains the objective, a new design must prevent harmful state interference on the actual speculative stream. Further tuning the same five or six wires on these exposed benchmarks is unlikely to resolve that question. A credible new test needs frozen update, admission, and repair policies, a matched raw learner with every other change enabled, an untouched collection of applications, and timing on the same implementation. Keep the earlier results and all adverse cases in any comparison. No manuscript was drafted and no submission was made.

## Final encoding decision after the live retention screen

The [three retention controls](survival/README.md) increased errors across all five key choices, even when restricted to the first eligible use. Archive this line and deprioritize further refinements. Preserve the exact theoretical results within their stated contracts. Future hypotheses can focus entirely on other branch prediction and speculative execution mechanisms. No speedup or publication-readiness claim.

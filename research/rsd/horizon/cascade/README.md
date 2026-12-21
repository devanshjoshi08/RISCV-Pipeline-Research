# Reject early resolution of adjacent same-target branches

**The first-branch opportunity is zero across the 68 RV32 images and 27 confirmed cases across 24 million measured CBP instructions.** Neither architecture meets the [screen](PLAN.md). No core simulation is warranted for this pair rule.

## What could be resolved?

Consider two adjacent, side-effect-free conditional branches A and B to T, with T outside the pair and distinct from the fall-through after B. Evaluate B using the operands it would see after an untaken A. The PC after the sequence is T if A OR B, otherwise the fall-through after B. If B is true, a late input unique to A need not hold up the destination. A false B leaves A necessary. A true A similarly makes B irrelevant to the destination.

The primary event has A predicted taken but actually untaken, followed by a taken B. The first direction was wrong, but the correct target of the whole pair already equals the destination of a taken A. Avoiding recovery would require knowing T, obtaining B despite the taken prediction at A, evaluating B in time and preserving precise state. Even when control is settled, the two possible histories are taken versus untaken then taken. Retirement counts, traps, training and history can still require A. A correct-path trace does not reveal the counterfactual condition at B when A was taken.

## Evidence

**RV32.** Across 50,937,474 instructions, the [site census](../diamond/shapes.csv) and recorded instruction words give 18 adjacent pairs, 17 with a register used by A but absent from B after removing x0. For each pair, the primary count is bounded by the smallest of A errors, A fall-throughs and B taken outcomes. Those counts need not coincide. The bound is zero even before the operand restriction, under all three simulated prediction modes. The 181 raw errors at the union of these sites overstate this opportunity. Only one pair has a taken B, in optparse at byte addresses 7188 and 7192. A has no raw errors there. The [image table](rv.csv) includes second-branch ceilings and the separate gap relaxation.

**CBP 2025.** Both [early](../../cbp-time/README.md) and [later](../../cbp-later/README.md) windows use the archived 4,096-bit CompactTage policy 0 with 30-bit history. Each uses 400,000 instructions of warmup and two million measured instructions. The six categories provide related pairs of windows. The [reader](cbp.cc) requires sequential fall-through beginning and ending inside measurement. It joins predictions by conditional order and verifies the low 32-bit PC, history and actual outcome, while comparing full addresses for targets. An untaken branch lacks its target in the trace, so we use the unique taken target observed at that PC anywhere in the window, including warmup. A never-taken A remains unknown. We exclude targets from A through B+4 inclusive.

| Observed A untaken, B taken | Adjacent | 1–3 non-control instructions between |
|---|---:|---:|
| Known common destination | 257 | 8,811 |
| Wrong first prediction | 27 | 272 |
| Wrong second prediction | 57 | 1,367 |
| Both wrong | 13 | 99 |
| Wrong first with an input unique to A | 27 | 227 |
| Of those, unique input recently loaded | 0 | 128 |
| Additional possible wrong first, unique input, unknown A destination | 44 | 451 |

All 27 confirmed adjacent cases occurred in media, 16 early and 11 later. A post-hoc check found earlier taken observations for both PCs in all 27, which does not imply a BTB hit. Even assigning every unknown-target candidate to the same destination gives 71 over 24 million instructions, about 0.003 per thousand. Just one qualifying window would require 200 cases. The rule required two categories qualifying in both windows, plus four RV images over the same rate. Both counts were zero.

The [window table](cbp.csv) separates unknown targets and different targets. `unique` means there is a recorded A input absent from B, omitting the trace's zero-register ID 65. `load` means the most recent recorded writer of such a register was a load within eight preceding instructions. This direct-dependence proxy misses indirect chains and says nothing about cache hits or operand arrival. An instruction classified as a load may have multiple outputs. The predictor trace stalls after a wrong guess and supplies no actual opportunity to execute B in parallel. A second miss can overlap the first count and cannot be added as another independent early resolution.

With gaps, the raw RV first-error ceiling for unique inputs rises to 998, and five images reach the rate threshold. This intentionally broad bound checks PC spacing alone, permits overlapping pairs and ignores control flow within the gap. The CBP relaxation requires dynamic sequentiality. Even the latter can include state changes, memory operations, traps or value dependencies between the tests. It does not justify treating an intervening region as empty. These results apply to this shortcut and these exposed windows, with no timing inference.

## Closest earlier approaches

- [US10013255B2, Figs. 6–10](https://patents.google.com/patent/US10013255B2/en) already describes hardware transformation of multiple conditional branches, including a shared target and handling intervening instructions. [EP1003095B1, background](https://patents.google.com/patent/EP1003095B1/en) also cites older IBM work checking multiple conditions for one destination concurrently. These are direct objections to any broad novelty claim.
- [Itanium parallel compares, vol. 1, p. 172](https://kib.kiev.ua/x86docs/Intel/Itanium/IA64_SDMs/245317-005.pdf#page=183) combine compound conditions through predicate registers. [Dynamic hammock predication](https://cseweb.ucsd.edu/~calder/papers/PACT-98-DP.pdf) predicates work around short fork/join regions. A gap can require exactly that sort of machinery.
- [AMD Zen 4 guide, §2.9.3](https://www.numberworld.org/blogs/2024_8_7_zen5_avx512_teardown/57647_zen4_sog.pdf#page=28) describes fusing a flag-producing operation and its consuming branch. [Fusion-based hybrid prediction](https://moss.csc.ncsu.edu/~mueller/pact02/papers/loh240.pdf) combines multiple predictors' opinions. [A 2025 RISC-V hybrid predictor](https://doi.org/10.1109/ICCCAS65806.2025.11102589) supports concurrent predictions in a fetch bundle. These address operation count, prediction quality and prediction bandwidth respectively. The test here asks when the younger condition can logically fix the destination despite a pending older condition.

## Reproduce

From `research/rsd` run the first command for offline verification. It rechecks RV instruction encodings and aggregates the pinned [CBP count bins](cbp_counts.csv). Status 0 means different target, 1 shared and 2 unknown. First and second mark prediction errors. The optional full command needs Python 3, C++17, little-endian input and the two window directories above with their sibling `runs/<category>_0/predictions.bin` files. It verifies decompressed window and prediction digests against both original manifests, regenerates all bins and checks measured conditional and error totals. Both checks passed. No raw traces are included.

```sh
python3 -B horizon/cascade/check.py
python3 -B horizon/cascade/check.py --windows "$EARLY" "$LATER"
```

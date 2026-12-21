# Out-of-order branch prediction research

Opened 2026-12-20 on research/ooo-branch-memory. The objective is a reproducible reduction in execution time on out-of-order RISC-V through branch prediction. IEEE Transactions on Computers is the intended venue. Work here is pre-publication research. Keep the manuscript on hold through independent replication of a novel result. The original repository and untracked evidence remain in their initial worktree.

## Decisions recorded before new simulations

- R0. Rebuild the pinned RSD revision using the archived pilot in preliminary. Require exact agreement in the six CSVs covering recurrence, update sensitivity and memory controls, and independent ISA and register checks. Resolve mismatches before extending the results.
- E1. Test whether training memory dependence index 455 earlier causes the 24-pass sort ranking reversal. Leave every other index adaptive. Cross six and ten active gshare bits with native, suppress-only-455, and identical forced training at calls 8 and 12. Also exchange early and late schedules. Trigger at retirement of the call, allowing for commit width. Record attempted, suppressed and applied training, guard write conflicts, require identical outputs and retired work. Expect six to regain an advantage with matched timing if the asymmetry is causal. Call boundaries are approximate interventions. No assumption that all signals originated on correct paths.
- E2. Screen independent non-cryptographic embedded workloads under the same histories and adaptive versus fixed-empty memory prediction. Include all attempted programs, correctness failures and null results. Three pilot kernels and all E2 inputs are exploratory. Reserve new workloads and inputs for later tests.
- E3. Stress the persistent-bit assumption with a finite lifetime for restrictions. Compare against a PC-only baseline and a compact multi-history direction predictor using the same nominal counter-table bit budget. Model latency, ports, metadata and training rules separately before calling a design competitive. Keep any simulation-only advantage explicit.

## Decision rule

A general mechanism requires effects on independent programs, inputs and a second processor or memory predictor. If a crossover is confined to one deterministic sort and permanent state, stop optimizing it. Trace the cause before proposing hardware. Check whether misses, elapsed cycles and load scheduling change together. Distinguish address aliasing, training on squashed paths, normal issue timing and changes in other resources. Use total cycles for identical binaries, keep startup separate where possible and report every slowdown. No perfect or disabled predictor is a deployable comparator. Disclose Codex assistance and preserve the human review trail.

## Evidence organization

The dashboard records decisions. The preliminary folder is an archived copy of the 19 December experiment. Reproduction logs, experiments, independent audit, literature and workloads have separate directories. Use scratch builds outside the repository. Never overwrite the archive, push changes or start manuscript drafting during exploration.

## Extension before seeing E1 or E3 results

- E4. Carry all five E2 workloads into the PC-only and tagged controls. Run all four predictors with native and periodically cleared memory dependence state. Use complete program time as primary and also record call windows. Geometric means are descriptive and workload-weighted equally. Include both gshare histories in every report.
- E5. Test whether the native sorting reversal and its sensitivity to aging survive a change in input. Four preselected 32-bit starting seeds are 0x12345678, 0x31415926, 0x9e3779b9 and 0x27182818. Keep addresses, binary layout, call count (24) and algorithm constant. Change only the two immediate fields generating the seed. Run both history lengths with native and clearing controls. Judge consistency over all four seeds. These are robustness checks on a single algorithm, never four independent applications.
- Clearing baseline. A rotating maintenance counter clears one of 1,024 flags every 64 cycles on idle write slots. A conflicting real update skips that clear. This design removes indefinite retention for many entries, with no absolute expiration guarantee. It is a control and has not been tuned. The tagged control is a simplified test of history diversity, with three short tagged histories and idealized training. It is not full TAGE.

## Tagged predictor correction

An independent review identified an asymmetry during E3/E4. The initial tagged implementation trains conditionals yet supplies directions on all BTB hits. Mark those tagged rows superseded. Retain source and results. Rerun both tagged memory modes on every workload with training on all valid branch results, consistent with stock gshare. Include matched reruns of gshare to guard side effects. Other implementation differences remain, including recomputed providers at training, extra ports and no extra timing charged.

## E6 follow-up after the call-boundary test

Native entry 455 was applied at 1,531,667 completed instructions for six bits and 2,449,778 for ten. E1's call-boundary interventions moved training earlier by unequal amounts. Cross both true instruction thresholds with both histories, including the two diagonal cases. Record the actual retirement count at the first eligible edge. Report any diagonal mismatch because the same count can persist across clocks. These follow-up thresholds are estimated on the same sort trace. They cannot be used for an online predictor or independent validation.

## E7 passive trace

Observe commits, branch resolutions, queue choices, load and store execution and recovery within 100 cycles before and 140 after the six known native request edges. Match the same full-run cycle totals, register dumps and write times as R0. Use architectural PC, instruction serial, active-list slot, load queue slot and address. Serial numbers wrap. Restrict joins to the immediate event window and distinguish a store that retired from a discarded younger load. This post hoc trace is exploratory.

## E8 exploratory policy after inspection of the native traces

Gate only the memory predictor training write when a concurrent branch redirect squashes the triggering store. Do not disable any ordering checks or recovery. Also test a coarser rule that skips all training during a branch redirect, including surviving stores. Use the same six/ten-bit selectors on the original sorting run plus all five benchmark images, and the corrected tagged predictor with the selective gate. Compare against native, clearing, and address-only direction controls. Require cycle improvements beyond the strongest simple alternative on independent workloads before treating this as a promising optimization. Counterexample sought explicitly, including regressions from preventing useful learning. No index or benchmark names in the policy.

## E9 layout sensitivity, after E8

E8 failed the independent-program test. Before retiring this filter, challenge the possibility that the original five layouts hid its effect. Link 4, 64 or 256 bytes of unexecuted padding after the loader, before the benchmark objects. Keep assembly, compiler flags and input fixed. This can move constants, change instruction-cache placement, aliasing, and linker relaxation. Treat each layout as a sensitivity check. Within each binary compare native PC-only, six-bit, ten-bit and corrected tagged controls, then selective gating for the latter three. Count wins, ties and losses against each respective native run. Track both the fastest native control and the geometric mean within each program. Require reproducible improvement beyond the fastest ungated comparator across independent programs to reopen gate development. Check outputs and executed work per image independently. Include every layout.

## E10 branch baseline audit, motivated by E9

On the original sglib-combined, g10 has 11,688 decode flushes and the tagged model has 2,696. RSD already stores whether a BTB entry represents a conditional branch. Both predictors consult direction counters even for nonconditional hits. Test whether a basic handling change accounts for the gap before attributing any of it to history selection. First force taken on nonconditional BTB hits while retaining training. Then additionally restrict direction training to conditional branches. Keep BTB training, fetch history repair and memory prediction unchanged. Use all four direction predictors on all 20 images, including same-build unmodified controls. Compare decode flushes, backend recoveries and cycles. Conditional-only training can affect queue pressure and table interference. Neither rule is a novelty candidate. A BTB hit can be aliased or predict a stale target.

## E11 discarded fetch lanes

The E10 source audit found that a taken unconditional jump in fetch lane zero discards lane one, yet the history loop can still shift a conditional BTB hit from lane one. Test all 20 images with ten-bit gshare under jump modes 0 and 2. Add counters for eligible pairs, pairs without an execution-stage history repair on the same edge, and changes in resulting history. Compare original logic and suppression of that shift alone. Check untouched runs against E10. A skipped shift is a baseline issue to characterize. A speculative history bit need not represent an instruction that would have retired, and its removal could harm prediction.

## Next decision after E11

Deprioritize memory training suppression. Preserve the interaction as a diagnostic for future branch predictors. The open question is why the tagged comparator wins in two programs but loses on the other three. Its update path is more permissive than stock RSD.

1. E12 will separate access to updated counters, number of training ports, and prediction-time versus resolution-time choice of tagged provider. Match queue capacity, report dropped or overwritten updates and count retired conditional misses separately from jumps. Start with existing images for mechanism debugging. Keep stock and history-masked baselines. Check the result with native and finite memory state.
2. Before any parameter search, freeze a holdout list of additional branch-heavy and branch-light applications with independent inputs and output checks. Test multiple layouts and report losses per program. Include a realistic small tagged predictor and equal-storage alternatives, with latency and metadata charged. If the current gap vanishes with equivalent training resources, treat it as an evaluation artifact.
3. Only propose a design if the residual effect points to an implementable mechanism distinct from past work. Recheck primary literature, validate on disjoint workloads and an independent out-of-order model, and require independent review before any manuscript.

## Follow-up experiments for the decision

- [E12](e12/METHODS.md) matches branch training service, tests stale counters and provider choice and distinguishes retired conditional errors from backend recovery events. [Six new kernels](holdout/SELECTION.md) were fixed before their RTL simulations. Subsequent comparisons on these images are exploratory once their outcomes are known.
- [E13](e13/DESIGN.md) crosses nine memory policies with four branch predictors to separate persistent restrictions, squash timing and over-broad store waiting. Includes all six additional programs, five originals and positive-control sort.
- [E14](e14/DESIGN.md) challenges the tagged result with a conventional hybrid under the same event arbitration. [E15](e15/DESIGN.md) changes a single dynamic branch prediction and intervenes on the subsequent memory state. Both are post hoc.
- Independently rebuild the archived experiments end to end. Keep the original data frozen. Reassess whether the evidence supports a general optimization, a narrow causal example, or neither. No FPGA work or manuscript drafting.
- [E16](e16/DESIGN.md) retests the five E14 direction predictors at all three additional E9 offsets across both cohorts. This tests dependence on code placement without treating layouts as independent programs.
- [E17](e17/DESIGN.md) tests both hybrid component predictions in isolation while training both, then separates jump treatment and rechecks the hybrid versus tagged choice with finite memory state. This closes the planned decision tests. The current scope is to decide whether an opportunity is supported, with independent hardware replication still required before a journal claim.

## Decision after E17

The original pilot and E1 through E11 passed a clean replay. The [decision record](DECISION.md) closes the interaction study for these workloads. The current filter failed the test on new programs. Preserve the sort as a positive control. Prioritize testing the source of per-branch selection errors over either changing the memory training rule or switching whole predictors by program. The next test requires per-branch instrumentation before claiming a cause. All eleven examined programs are now exploratory.

## Autonomous discovery after the assessment

The [prior decision](DECISION.md) closes the interaction assessment only. The new goal is to establish a novel, practically useful branch predictor. Continue testing alternatives after negative results. Preserve failures, separate discovery from transfer tests, use cost-matched designs and independently verified functional checks, then challenge survivors on an independent model. Do not draft a manuscript while the evidence is exploratory.

- [E18](e18/DESIGN.md) and [E19](e19/README.md) reconstruct the two component banks at lookup, attribute apparent chooser harm on identical versus differing execution streams and test cross-PC collision controls.
- [E20](e20/README.md) rejected sparse tagless exception votes. [E21](e21/README.md) tests whether the checkpoint can represent longer histories at fixed width. [E22](e22/DESIGN.md) deploys the selected transition in the RSD speculative path. Include conventional loop and longer-history controls.
- The eleven initial programs are development data. [Seven additional RISC-V workloads](extended/SELECTION.md) and [six CBP windows](external/SELECTION.md) are reserved for the first frozen mechanism. Once used, treat them as exploratory for subsequent designs. Further validation needs new programs or trace segments.

## After E22

The first phase representation regressed on BEEBS and is retired. [E23](e23/FREEZE.md) tests an age representation that recovers the most recent W−1 outcomes. Confirm transfer using every new workload, 20 independently selected ChampSim regions and the original CBP timing framework. Keep the nominal 4,096-bit table and the 30-bit checkpoint matched. Broader validation, logic delay, alternative layouts and prior art remain open. [E24](e24/DESIGN.md) implements the primary table in RTL to check the idealized software integration.

## Validation after the E23 freeze

1. Verify placement and compiler sensitivity. Repeat all fixed development binaries at the three pre-existing offsets and every available longer BEEBS case. Keep all eight transfer programs, even when a compiler optimizes away a tested loop.
2. Implement a conventional speculative loop count and check whether the encoded history still helps. Repeat with earlier count restore and suppression after a taken unconditional in lane zero. Freeze the direct fixed count, backward-branch count and run-length controls in [E27](e27/DESIGN.md).
3. Evaluate all available distinct final regions and larger predictor budgets in [E28](e28/DESIGN.md), and two disjoint windows of each [CBP trace](cbp-later/SELECTION.md). No tuning based on these windows.
4. Re-evaluate the branch and memory learning confound by crossing the E27 designs with rotating clears in [E29](e29/DESIGN.md). Keep all unadjusted outcomes alongside diagnostics. Recheck core equivalence with the guarded lane stream and hardware table.
5. Separate the representation result, functional verification and fixed-clock speedup from circuit and generality claims. Preserve [prior decisions](DECISION.md). Write no journal manuscript during discovery.

## Outcome and next tests

Completed [E30](e30/README.md) with the same corrected lane gate on GEHL. The [evidence and decision](DISCOVERY.md) support a compact history representation under explicit state and recovery constraints. All experiments E18–E30 are closed. Additional work for a broader performance or journal claim would require modeling real frontend timing on another implementation and validation on longer RISC-V application regions. Keep the frozen 30/31 comparisons and report matched iteration and speculative loop controls at the same time. A performance gain that disappears under realistic clock and workload assumptions cannot justify a broad deployment claim.

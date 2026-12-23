# Causal schedule perturbations and random allocation controls

## Why measure this

Several active rank interventions changed cycle counts and error totals on unrelated branches. To isolate the effect of a single perturbation, the experiment declares a trigger before each run. Use the first conditional at or after architectural ordinal 700,000 or 1,600,000. Do not select the trigger from its outcome, latency or baseline correctness. Each run has the same 400,000-instruction warmup and ends at 2,400,000. PIP and the public source inputs are as in [the branch-operand check](RANK.md). All tests here use value-independent cracking. These runs measure simulation sensitivity. A later change in prediction does not imply a change in the architectural trace.

## Repaired scheduler

The two no-op controls reproduce byte-identical conditional streams on web_0_0 and int_0_0. Each intervention also matches every branch before the chosen ordinal. Both traces come from the prior discovery set. Four perturbations per trigger distinguish inverting one prediction, adding a cycle and clearing the fetch bundle (bubble), adding only the cycle (delay), and clearing only the bundle counters (reset). Delay and reset are mechanism probes. A reset without advancing the clock can create extra fetch capacity.

| Trace and threshold | Invert | Bubble | Delay | Reset |
| --- | ---: | ---: | ---: | ---: |
| web 700k | 822 | 868 | 868 | 0 |
| web 1600k | 216 | 210 | 210 | 0 |
| int 700k | 1,074 | 0 | 1,063 | 1,057 |
| int 1600k | 246 | 262 | 262 | 0 |

Counts are later predictions with a changed direction. They exclude the trigger. On web at 700k, adding only one cycle produces 421 new errors and removes 447. The first changed direction comes 60,090 instructions later. The final difference occurs 845 instructions from the end. Opposing changes can cancel, so do not infer convergence from total errors. Some interventions have zero changed directions. The result is deterministic sensitivity on the two tested prefixes. No rate of occurrence, silicon performance effect or workload-wide generalization has been established.

In `perturb_pilot.csv` and `perturb_bundle.csv`, `cycle_delta` equals trial minus control, so negative means shorter. `extra` and `repaired` refer to downstream differences only. `unchanged_tail` counts trailing architectural instructions after the last changed conditional, or the remaining horizon when none changed. `shift_tail` also requires matching the same fetch and execute time offset. These describe observed outcomes, with hidden states potentially still different. The histogram fields `flip_N` and `long_N` are exclusive bins through N instructions after the intervention, for changed directions and changed resolution latency respectively.

## Stock scheduler

The PIP TAGE component uses one evolving random state and mixes in the current path history and history position. Both differ with update timing. It consumes random draws in speculative history update via the loop logic and again during out-of-order resolution. A prior preliminary run in `rng_pilot.csv` did not label the first phase independently. It assigned some random loop draws the preceding execute-update identity, so use its original stream digests only. An explicit callback-boundary assertion in the subsequent experiment found this defect before any complete replay. Revised instrumentation rejects draws outside either valid callback, tracks both identities and checks per-site uniqueness. The earlier failed run left only a header and an error log in `tape_pilot.*`.

## Commands

Run from this directory after the stream checks in `RANK.md`. Shell redirections name the existing checkpoints. Use new output paths for exploratory changes.

```sh
python3 -B trajectory_perturb.py > perturb_pilot.csv
python3 -B trajectory_perturb.py --modes delay reset > perturb_bundle.csv
python3 -B tape_trajectory.py --causal > tape_paired.csv
```

## Matched random draws

`tape_paired.csv` uses the upstream scheduler with fixed-width cracking. It compares one extra fetch cycle without clearing the bundle. PIP's TAGE component uses only the low seven bits or fewer at six draw sites in `cbp2016_tage_sc_l.h` at original lines 1417, 1426, 1430, 1697, 1749 and 1751. These control an allocation gate, depth and parity choices, loop aging, loop way selection and its allocation gate. Site results can be overwritten or gated later, so differences in masked values are not counts of table writes. The random state mixes the path history of the currently active fetch stream, including updates for branches that were fetched after the branch resolving. This is a source of sensitivity alongside changed update order, timing of predictor information, aliasing and other feedback paths.

An initial untouched run records every draw. Each `rng_tapes/*.stock.bin.gz` decompresses to 2,400,001 rows of 12 bytes. Row zero is reserved. The first six columns hold speculative-update draws and the next six hold execute-update draws in the source order above. Value 255 means no draw. Check the input and tape digests in the CSV. The implementation asserts that each valid site is recorded at most once per dynamic macro and callback. Replaying all matched values with no other change reproduces directions, fetch cycles, execute cycles, branch count and final elapsed cycles exactly. Counts are 583,730 web draws (5,374 speculative) and 321,655 int draws (267 speculative).

In a perturbed run the replay substitutes the recorded low bits only for matching sites and uses the native draw on any new request. The underlying generator still advances. This is a retrospective control for effects transmitted through random decisions. The baseline tape is unavailable to actual hardware and is not a predictor. Any requested draw absent from the original tape counts as `tape_miss`. The field also counts unmatched sites for other treatments even when no replay occurs. `misses_before_flip` counts them before the first changed prediction. `masked_changed` compares low-bit predicates of native draws before substitution. The paired prefix hash is checked up to the trigger and the trigger's direction, fetch and execute time are checked separately.

| Trace and threshold | Native changes | Coupled changes | First later change, native / coupled | Coupled missing / requested | Cycle delta, native / coupled |
| --- | ---: | ---: | ---: | ---: | ---: |
| web 700k | 923 | 28 | 18,539 / 116,966 | 95 / 583,547 | +1,373 / −147 |
| web 1600k | 0 | 0 | None / None | 0 / 583,730 | 0 / 0 |
| int 700k | 1,033 | 107 | 4,943 / 34,079 | 346 / 321,751 | +568 / −397 |
| int 1600k | 247 | 0 | 51,662 / None | 0 / 321,655 | +209 / 0 |

Every coupled case has zero missing draws before the first changed direction. At int 1600k the immediate timing change alters the duration of 92 branches. After 527 instructions the remaining 799,463 instructions have matching conditional timing, and directions match throughout. Under uncoupled randomness, changed directions persist almost to the end. At int 700k many durations still differ late in the coupled run. The causal interpretation is specific to these pairs and should not be extrapolated to an average speedup or a general variance reduction.

An online comparison switches both controls to a deterministic per-event seed and that event's latched history once the 700k trigger is reached. Both runs have the original prefix and one adds the same fetch delay. Rows `local-control` compare switching alone with no switch. Rows `local-delay` compare switching plus delay with switching alone. The paired delay changes 93 web and 613 int directions. The cycle differences are +65 and −1,286. Switching alone changes 860 web and 1,107 int directions. This is independent evidence for substantial sensitivity, with residual effects despite common choices. Exact event identifiers, mixing logic, capability to restore speculative state and full source-model fidelity remain uncosted.

The result concerns sensitivity to one controlled perturbation and related allocation choices. It is not stochastic nondeterminism under exact replay. Sample sizes are too small for broad efficacy or confidence claims. The strongest next test would use an independent prediction mechanism, multiple independent common streams, comparable draw distributions, and direct evaluation of ranking variance and bias.

```sh
python3 -B verify_trajectory.py
```

## Frozen phase-aware ablations

`rng_frozen.csv` is the corrected comparison at the 700k trigger. Its native records match the original and perturbed `tape_paired.csv` stream hashes and cycle differences. The 1.6M trigger has phase-aware tape results only. Exclude the provisional `rng_pilot.csv` and incomplete `rng_phase.csv` from effect estimates. The latter correctly revealed an overstrict assumption about matching random calls at the same site. Prior optional calls can change the position of a draw even when the branch and site match.

| Mechanism from trace start | Web directions changed | Int directions changed |
| --- | ---: | ---: |
| Native | 923 | 1,033 |
| Prediction-time history in the generator | 834 | 1,162 |
| Generator reset to zero every 4,096 fetched instructions | 825 | 1,008 |
| Per-event seed with prediction-time history | 238 | 580 |

These four runs have different pre-trigger trajectories by design. Only compare paired perturbations within a row. The last row has 374 web and 1,196 int common-site draws with a changed position within their callbacks. Exactly zero draws differ at a matched site and matched position. It is a per-callback stream. The retrospective tape instead restores draws by site even when a prior optional call differs.

In native web, 170,569 initial draws match in identity, inputs and result. The next draw belongs to macro 699,700 at execute time. It has the same site, draw position and starting state. The fetch cursors are 700,004 versus 700,002. The active histories differ, and the masked allocation-gate predicate differs there before any changed prediction. In int, the first differing history input occurs after 39,192 matches at macro 699,922 with fetch cursors 700,023 versus 700,007. In this case the first differing masked predicate occurs later. The generated raw probe's line 1459 corresponds to original PIP line 1417. Distinguish the first active input divergence, the first masked difference and an actual predictor write. The experiment does not directly log table writes.

Common random numbers and event-keyed streams are established simulation methods. [Buffalo, Pearson and Klein](https://arxiv.org/abs/2603.11084) discuss drift after diverging call sequences. [gem5 release notes](https://github.com/gem5/gem5/blob/develop/RELEASE-NOTES.md) describe separating random generators by component. A [related CBP predictor's MYRANDOM comment](https://github.com/AmpereComputing/cbp-ng/blob/2c5284ee1b3e1909d8de6808a0b809d44f6401e2/seznec_cbp2025.h) explicitly mentions small average MPKI variation and larger per-benchmark differences. The narrower observation here is that the first draw can change inside a single predictor before draw order, draw count, or the branch stream diverge. The source is different active histories at the same draw. This observation alone is insufficient to establish novelty.

```sh
python3 -B rng_trajectory.py --rng original latched local interval --seeds 700000 > rng_frozen.csv
python3 -B tape_trajectory.py --causal > tape_paired.csv
python3 -B verify_trajectory.py
```

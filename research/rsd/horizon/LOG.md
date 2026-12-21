# Experiment log

20 December 2026, isolated worktree. Plans and per-program artifacts are co-located. Preserve the complete [earlier log](../tc/LOG.md), [implementation controls](../tc/cross/README.md), and [encoding closure](../tc/survival/README.md). All new tests use exposed programs or traces. No hardware or benchmark was tuned to a favorable subset. Exploratory diagnostics, controls introduced after results and studies using hindsight are labeled below.

## Parallel screens

| Study | Test and result | Decision |
|---|---|---|
| [Fallback learning](learning/README.md) | Confidence-only updates caused 92 extra errors on six images, also losing all four alternate routings. Exact [clairvoyant analysis](learning/BOUND.md) capped savings at 584 of 94,806. | Stop even with an optimistic low-bit policy. |
| [Recovery](recovery/README.md) | On 17 programs, stable first-cycle tag proposals occurred 0.351 and 1.031 times per thousand cycles in the two groups. One of nine and five of eight cleared the threshold. | Stop for lack of breadth. |
| [Memory replay](memory/README.md) | Of 4,115 accepted ordering violations on 68 images, only 31 were still queued or already rejected. Post-hoc, 2,252 coincided with result arrival under the stricter filters. Excluding recursion leaves 859 in 50.54M instructions. | Both fail generality. Store and load timing must be measured together. |
| [Control cascades](cascade/README.md) | Zero first-branch errors on adjacent shared-target RV32 pairs. Only 27 confirmed examples among 24M measured CBP instructions. Wider gaps were separately counted. | Stop. |
| [Conditional operations](diamond/README.md) | No matched short two-arm operations at 4,871 sites. Positive decoder fixtures pass. | Stop matching, separately test the common one-arm case. |
| [Predicated operands](shadows/README.md) | Only 638 earlier first consumers out of 178,212 eligible operations. One program supplied 637. | Stop. |
| [Indirect targets](targets/README.md) | A target missing locally could come from another recent PC in 115 RV32 cases. CBP opportunities occurred only in media. | Stop shared target supply. |
| [Return stack](returns/README.md) | No nesting repair opportunity at depth 16 across 12 CBP windows and 95 ChampSim regions. All 23 and 194 residual failures respectively involved an empty stack. | Stop stack-slot repair on correct-path data. |
| [Younger redirects](speculation/README.md) | Even perfect filtering of 15,721 alerts yielded only 416, 158 and 1,026 actionable older misses in three groups. A second observer traced 8,764 of 18,931 squashed conditional redirects to older indirect jumps or calls. | Stop. A core lacking a dedicated indirect predictor confounds this signal. |

## Load-dependent decisions

1. [Comparison reuse](load/README.md) reached 56,931 ideal corrections, but only 21.19% survived finite delayed storage. Preserved the first model. A second implementation on the six longer applications and exact input checks exposed dominance by storing the loaded value.
2. [Branch-selective retention](recent/README.md) lost to generic admission at both sizes. The [timing pilot](timeliness/README.md) on three selected programs found little lead over the returning data.
3. [Bypass](bypass/README.md) replayed 68 passive core runs. Just two of the other 65 passed the required rate for a nonadjacent, prebound, two-tick path. Longer-distance and hardware checks followed scoring. Direct load fusion has close precedents.

## Multi-stage prediction and cost

1. [Override allocation](overrides/README.md) tested six policies including stock, across 12 windows, then ran four web diagnostics. A failed early observer expected all updates at termination. Corrected the observer and tracked pending updates. The saved override bit was nearly redundant. A policy saving 237 misses lost 6,587 cycles.
2. [Teacher repair](teacher/README.md) logged 12 stock callback streams and compared six training schemes. Independent verification reconstructed one window. The primary choice failed, then transition enumeration, bank arbitration, receipt tracking and bounded queues traced instability to asymmetric update loss. The queue test also failed. No speedups measured.
3. [Cost ranking](cost/README.md) reran all 12 stock windows with exact simulator miss charges. Four sites met the duration screen. Sixteen failed breadth. Equal-access controls and a 36-run ideal-direction experiment diagnose why coverage and speed may differ. Keep every group in the aggregate. This is a sensitivity study.
4. [Equal-access check](cost/equal/README.md) repeated 13 changed runs, reusing eleven identical schedules after verification. Timing-aware assignments still won under ideal answers. The separate [live choice](steering/README.md) ran 72 trials including stock. Unweighted corrector wins beat time weighting and full TAGE-SC-L beat every selector. Retain the diagnostic distinction between high cost and practical correctability. No performance claim follows for RISC-V.

[New workload feasibility](corpus/README.md) verified an RV64 STF input. It has only 138 conditional PCs. Its role is validating the decoder. Keep larger, unseen, independently chosen inputs separate from this archive.

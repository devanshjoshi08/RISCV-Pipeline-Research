# Reject confidence-only training of the fallback

**Kill this candidate.** When a tagged table won, writing just the fallback's hysteresis bit added 92 errors to the six-image native replay. All four alternate key routings also lost. A [post-hoc exact bound](BOUND.md) shows even clairvoyant low-bit writes could save only 584 of 94,806 regular errors under these timing and provider constraints. The [prespecified cutoff](PLAN.md) required 949.

## What changed

In the [SoomRV predictor](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/TagePredictor.sv#L34-L51), the bimodal fallback trains on every service. The concern is a mismatch between examples seen during training and those reaching the fallback at prediction. We tested whether examples covered by the tagged tables should affect the strength of the bias while leaving directional changes to uncovered examples.

All four rules train normally when the recorded provider ID is 0. Otherwise All still trains normally, Provider skips the update, Errors trains only if the saved vote before the loop override was wrong, and Hysteresis writes the outcome directly to the low bit. With two-bit binary encoding, a high and low bit that agree represent a strong prediction. A covered outcome that agrees with the physical sign therefore strengthens it. A disagreement weakens it. A covered example can leave a counter weak indefinitely. In particular, two covered taken outcomes from 00 lead to 10 under All, 00 under Provider and 01 under Hysteresis. Only All predicts taken on the next uncovered lookup if the writes have settled.

No new history or table entries are needed. A hardware implementation could reuse the base table's unused initialization flag in the delayed write record for this gate. Preserving the physical direction requires a separate low-bit write enable or equivalent logic. Nothing here demonstrates such a circuit's timing or energy.

## Primary results

[Totals](totals.csv) count the six archived Exit images with the guarded exit-only loop policy. There are 3,272,805 regular requests, including 1,391,555 base-provider requests with no selected loop vote. All other regular directions stay fixed. The denominator for the decision is all regular errors.

| Rule | Base errors eligible to change | Total regular errors | Fixed vs All | Spoiled vs All |
|---|---:|---:|---:|---:|
| All | 3,243 | 94,806 | 0 | 0 |
| Provider | 3,083 | 94,646 | 818 | 658 |
| Hysteresis | 3,335 | 94,898 | 655 | 747 |
| Errors | 3,958 | 95,521 | 669 | 1,384 |

Hysteresis changed 1,402 predictions across 117 program and packet address pairs. It won two [images](images.csv) against All and none against Provider, with one tie against Provider. After dropping any one image it still added 8 to 137 errors against All. The largest adverse [packet](packets.csv) was SMAZ at halfword address 0xec8 with 125 fixes and 203 harms. The largest benefit occurred in Quadsort at 0x17c0 with 48 fixes and 9 harms. TOML as a whole added 84 errors.

The [screen](screen.csv) reports candidate minus control. Against All, Hysteresis added 534 errors on Repeat, 293 on Older, 1,637 on Tag and 662 on Row. Provider's modest primary benefit also reversed on each sensitivity routing. No control is promoted. These routings reuse the same exposed inputs.

## Prior work and interpretation

- [Seznec et al., Alpha EV8, §§4.2–4.4](https://ctho.org/toread/seznec02design.pdf#page=3) describe selective updates in a hybrid including a bimodal predictor, with separate prediction and hysteresis accesses. [BOOM's two-bit tables](https://docs.boom-core.org/en/latest/sections/branch-prediction/backing-predictor.html#the-two-bit-counter-tables) explicitly write resolved direction into the hysteresis array and condition prediction-bit writes on errors. Their state machine differs from this core's saturating counter. Separating these writes has clear precedent.
- [gem5 TAGE](https://github.com/gem5/gem5/blob/7a2b0e413d06c5ce7097104abef3b1d9eaabca91/src/cpu/pred/tage_base.cc#L524-L554) trains the fallback on a tag miss or as alternate when the provider lacks usefulness. [Seznec, CBP 2025, §2.2](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/cbp2025-final37-Seznec.pdf#page=2) updates an alternate on a miss with a weak longest match. [Ros, CBP 2025, §§2.2.2 and 2.3](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/cbp2025-final2-Ros.pdf#page=3) tracks a second alternate for training and filters allocations on successful loop predictions. These are stronger precedents than indiscriminate training. Our Errors control lacks confidence gating and targets the base even when a different table supplied the alternate. Its failure says little about those methods.

The narrow test concerns conditioning a low-bit-only base write on a tagged winner. No novelty claim follows. A changed base can affect alternates, usefulness, future installations, wrong-path activity and the timing of future feedback. All those consequences are omitted. This screen measures service-direction errors on frozen inputs and gives no live IPC result.

## Check

From `research/rsd`, run `python3 -B horizon/learning/check.py` with Python 3 and a C++17 compiler. A single temporary build and serial replay take about 11–14 seconds here. The command checks the plan digest and compares all evidence files. `--write` regenerates them.

[check.py](check.py) verifies both [survival captures](../../tc/survival/PLAN.md) per input and records [digests and decision](audit.txt). [replay.cc](replay.cc) trains on every applicable service, including nonregular requests. It samples the low 11 bits of the halfword PC, merges lookups by timestamp, and reproduces the [delayed counter writes](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchPredictionTable.sv#L48-L71). A service at t samples the pre-edge state, commits at t+1 and first affects reads at t+2. Ordinary saturated updates make no assignment. The candidate preserves the sign visible at commit. Every regular base vote under All agreed with its logged pre-override vote, 7,300,658 checks in total. The separate Y records exclude all selected loop votes from changes, including agreements. The audit checks all per-image baseline totals against the [earlier census](../../tc/survival/requests.csv).

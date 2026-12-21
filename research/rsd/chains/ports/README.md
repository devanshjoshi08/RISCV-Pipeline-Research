# Direction when part of a TAGE entry is busy

**Drop this read-write collision mechanism.** With four subdivisions the fixed strong default recovers 73% and 62% of a small increment. Even eliminating the entire modeled error penalty would recover only 0.116% and 0.107% of the two baseline error counts. [The plan](PLAN.md) required 0.5% in both. [Prior work](PRIOR.md) also limits what could be claimed about splitting counter fields and suppressing writes.

| Set and subdivisions | Stock errors | Blocked Δ | Strong Δ | Weak Δ | Medium Δ | Perfect strength Δ |
|---|---:|---:|---:|---:|---:|---:|
| Pilot ×1 | 74,277 | +308 | +108 | +170 | +89 | +64 |
| Pilot ×4 | 74,277 | +86 | +23 | +60 | +20 | +19 |
| Reserved ×1 | 69,451 | +195 | +70 | +92 | +66 | +54 |
| Reserved ×4 | 69,451 | +74 | +28 | +30 | +21 | +18 |

[All windows](results.csv) · [Summaries](summary.csv) · [Decision](decisions.csv) · [Update demand](updates.csv)

At four subdivisions, 182 originally correct pilot predictions become errors and 96 errors disappear under ordinary blocked reads. For reserved data these counts are 110 and 36. Gross changes matter. The net unresolved duration associated with those changes increases by 2,364 and 724 ticks. Under strong defaults the corresponding changes are +701 and −1,197. These are sums of observed branch lifetimes with signs, without a new schedule.

## Scope and checks

* [Build](build.py) instruments the original TAGE-SC-L on the corrected calendar. [Probe](probe.hpp) snapshots touched rows after prediction is recomputed for update. It records tag or counter changes on active indices, omitting separate usefulness, allocation metadata and silent writes. The bank comes from the index's high bits and its table group. The optional four-way subdivision uses two low row bits. A bypass supplies any row written in the prediction tick. Other reads in a busy bank miss unless the split mode retains the tag and direction on strength-only writes.
* With 3-bit signed c, strength is (|2c+1|−1)/2. Strong, weak and medium use 3, 0 and 2. Strength 1 was not a tested default. Perfect strength restores the actual counter in this class only. The calculation assumes separable storage. It does not price implementation or encode a physical SRAM. A sign-changing write can still affect both arrays. Rerun the full predictor on affected lookups, undo the temporary substitutions and require the original answer. Every calendar log and full timing digest agreed with the passive run.
* [Decoder](read.cc) separates changes through warm-up from evaluated reads. Update counts include warm-up, tag and sign changes may overlap, and `extra1` and `extra4` count further write requests per bank-tick. Same-row bypass can coexist with other writes. Infeasible multiple writes get one busy indication, and multiple reads otherwise proceed. The split has no guarantee of throughput. This screen cannot characterize all fetch widths or a different scheduling policy. It models neither XiangShan's actual implementation nor its IPC.
* [Offline check](check.py) reads per-window counters and sparse changed decisions, derives both signs of every delta and recomputes the breadth test. Each changed record stores mode, one-based architectural ordinal, packed code, outcome, resolution duration. Bits 0–5 give blocked, strong, weak, medium, perfect strength and reference directions. The next four six-bit fields count matched blocked entries, those affected only by strength, bypassed rows and all blocked rows.

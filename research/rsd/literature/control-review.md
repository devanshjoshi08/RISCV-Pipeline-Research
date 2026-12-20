# RSD simulation controls

20 December 2026 · Static review of E1 and the revised tagged control against RSD 3ac575a. The cycle checks below use E1 logs from the same experiment.

**The single-index intervention is interpretable.** [instrument.py](../experiments/instrument.py) suppresses only the target’s ordinary writes, defers injection when another write owns the port and leaves ordering checks active. The [RAM](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/Primitives/RAM.sv#L15-L42) returns the old value on a simultaneous read. An applied write and the first affected load can occur at different times.

| E1 condition | Six-bit cycles | Ten-bit cycles | Six minus ten |
|---|---:|---:|---:|
| Set 455 at call 8 | 5,200,162 | 5,240,676 | −40,514 |
| Set 455 at call 12 | 5,065,029 | 5,109,095 | −44,066 |
| Six at 8, ten at 12 | 5,200,162 | 5,109,095 | +91,067 |

The last row reuses the cells above. [run.py](../experiments/run.py) targets call starts. Native writes at 1,531,667 and 2,449,778 retired instructions occurred 600 and 44,547 instructions later respectively. Replay both native counts under both histories and check native cycle reproduction. A stalled core can have several cycles at one count. The intervention identifies the effect of shifting an index, leaving the triggering branch and exact load identity open.

**Tagged comparison.** [Initial code](../experiments/tagged-initial.svh#L102) trained conditional branches only but used the prediction for all BTB hits, including jumps. [Revised code](../experiments/tagged.svh#L102) matches stock eligibility. Keep those runs separate. The tagged model has 4,096 direction-table bits like gshare. It recomputes providers at resolution and trains two lanes sequentially in one simulated cycle. Stock gshare uses saved counters and a write queue. Tagged hits count update-time matches. Compare against refreshed-counter gshare and match write bandwidth before attributing gains to tags. This is a simulation control with unpriced ports and lookup latency.

**Clearing.** The sweep attempts one clear per 64 cycles, revisiting each index every 65,536 cycles. Busy slots are skipped. Erase counts include writes to zeros. Count actual bit changes and skipped clears separately. Request logs stop after 40 ordinary requests. Compare several rates and a retired-work schedule, then finite Store Sets. [Mini-MDP, JSA 2026](https://doi.org/10.1016/j.sysarc.2026.103925) already combines a fast-decaying timer, longer-term confidence and load-queue pressure. A filtered small predictor needs this comparison.

# What did one wrong direction change?

[Planned test](DESIGN.md) · [Intervention code](patch.py) · [Recorded results](analysis.txt) · [Independent event comparison](../audit/verified-e15.txt)

The original sort set a persistent wait flag for load 0x171c on a discarded path. E15 changed **one dynamic prediction per history** at PC 0x1718, from taken to the actual not-taken outcome. The processor handled all other predictions normally. E15 then repeated the correction with a second intervention that reinstated flag 455 at its original retired-instruction count. Ordering checks, execution and recovery remained active in all six runs.

| History | Original cycles | Correct one prediction | Correct and restore flag | First learned call, original → corrected |
|---|---:|---:|---:|---:|
| 6 bits | 5,196,710 | 5,018,070 | 5,195,464 | 8 → 13 |
| 10 bits | 5,100,604 | 4,899,883 | 5,104,350 | 12 → 18 |

**What this proves locally.** For each trajectory, the older wrong direction was necessary for that immediate learning event in the tested state. In both runs the flag later returned. Restoring it increased cycles by 177,394 and 204,467 relative to correction alone, leaving −1,246 and +3,746 cycles relative to the original. This supports a causal role for persistent training in the large effect of a single wrong prediction. [E6](../experiments/E6/summary.csv) provides the separate between-history test, changing the winning predictor by controlling the activation of one flag.

**Limits.** The two dynamic instances were selected after viewing the original traces. They occur at different times. This is neither a strategy for finding them online nor a demonstration that they are the first points where the histories diverge. Restoring the retired count placed the write five clocks later or two clocks earlier than originally. Scheduling, cache state and later branch history can interact. Dividing the cycle contrasts would not identify a precise share attributable to the memory table. Timings include all 24 repetitions and should not be interpreted as pipeline flush latency.

**Checks.** Each serial number is interpreted only inside a bounded window. The first differing observable field is the lane-zero direction, after 153 and 165 matching behavior records. All 48 overlapping passive resolutions agree with E7. Each run retired 5,246,265 instructions and matched the original ROM and final register dump. In the passive excerpts, OVERRIDE identifies a candidate monitor event even though CORRECT is zero. In the restore excerpts, the final field of APPLIED indicates an injected write. The first number in each event is the monitor cycle.

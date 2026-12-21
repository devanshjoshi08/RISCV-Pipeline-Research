# Ranking future branch mistakes by the time they cost

**There is a real distinction between selecting frequent errors and selecting expensive ones.** The test with perfect answers shows why it is worth asking whether a real corrector can help those sites. It does not establish a practical speedup. The [initial breadth requirement](PLAN.md) failed at 16 sites, and previous work already ranks difficult branches and considers cost. See the [prior-art review](PRIOR.md), [independent audit](AUDIT.md) and [live test](../steering/README.md).

## Forecasting the next block

At the start of each 4,096-conditional block, look back 16,384 predictions. Rank full PCs by count or total cost of misses with results available strictly earlier. Use no information from the next block for the choice. Measure the duration of future misses at the chosen sites. These are fixed-trajectory coverage tests. A perfect ranking computed after observing each future block supplies an unattainable reference. All 720 blocks and 2,926,519 predictions come from 12 exposed windows. The two windows of each category are related.

There are two duration definitions. The plan specifies prediction to execution. A first implementation used the simulator's actual charge until fetch could restart, both for training and scoring. The charge can be longer. We reran the planned rule separately. Among measured errors, seven charges exceeded the corresponding execution gaps by a combined 843 ticks. Including warmup, eight differ by 980. The original test decision is unchanged.

| Sites | Definition | Miss-count ranking | Duration ranking | More ticks covered | Categories gaining ≥5% |
|---|---|---:|---:|---:|---:|
| 4 | Execution | 1,783,813 | 2,048,813 | 265,000 | 4/6 |
| 16 | Execution | 2,889,368 | 3,180,248 | 290,880 | 3/6 |
| 4 | Fetch charge | 1,784,103 | 2,049,152 | 265,049 | 4/6 |
| 16 | Fetch charge | 2,889,717 | 3,180,616 | 290,899 | 3/6 |

[Original definition](execute_summary.csv) · [Actual charges](summary.csv) · [Actual per window](runs.csv). The following diagnostics use the charged definition. At sixteen sites, integer, web and media pass, compression improves by only 2,377 ticks, infrastructure loses 192 and floating point ties. The two floating-point windows already expose all measured miss duration under the count rule. Cost-only PCs cover 381,865 charged ticks while displaced count-only PCs cover 90,966. Shared PCs contribute 2,798,751 to both.

## Testing access imbalance and timing feedback

The [access controls](CAP.md) limit demand or estimate equal-size uniform samples within each block. With the latter hindsight control, the four-site increase shrinks to 1.83%. The sixteen-site result retains 9.13%, or 8.21% excluding web. See [paired samples and caps](caps_summary.csv). These controls are diagnostic. A same cap does not guarantee the same number of selected instructions.

The [feedback experiment](FEEDBACK.md) froze 16-site selections from the stock run and granted perfect direction to the first 512 matching instances per block. We checked the sequence number, PC and outcome at every conditional, and every stock prediction bit. Recomputed timings can change later misses and updates. The issued oracle direction reaches the fetch stall decision. Native TAGE-SC-L still recomputes during training using saved history and current tables.

| Policy | Accesses | Corrections forced | Final errors | Total cycles |
|---|---:|---:|---:|---:|
| Reference | 0 | 0 | 74,257 | 7,993,646 |
| Count | 325,109 | 16,790 | 58,151 | 7,634,299 |
| Cost | 325,164 | 15,784 | 58,935 | 7,575,383 |

The cost assignment saved 58,916 simulated cycles (0.77173%) vs count despite leaving 784 more errors. Omitting web leaves 33,681 cycles (0.57129%). Five categories improved, four by ≥0.25%. Infrastructure barely cleared this cutoff. [All 36 runs](feedback.csv) · [Grouped results](feedback_summary.csv). The assignments differ in actual demand within 159 blocks. The [equal-access study](equal/README.md) separately matches those counts. At 316,161 selected instances per policy it still saved 46,907 cycles (0.61370%) while leaving 494 more errors. Removing web preserved a 0.67552% advantage. Thirteen changed schedules were rerun and eleven identical schedules reused. This adds a hindsight assumption about the smaller realized demand in each block.

A real processor cannot observe all mistakes it prevented or obtain perfect answers on request. An intervention also changes the latency of unrelated misses. This is a test of prioritization under a very generous assumption. It is neither an upper bound on all designs nor evidence for deploying a particular table.

## Verification

Run `python3 -B check.py --execute`, `python3 -B check.py`, `python3 -B cap.py` and `python3 -B feedback.py` from this directory. Each block row stores a local PC rank in numerical address order, preceding available miss count, summed duration, sum clipped per error at 64, future accesses, future misses and future duration. The checker always ranks on the preceding fields except in the explicit hindsight reference. The [guide](../README.md) covers raw times and rerunning the interventions. Never disable assertions.

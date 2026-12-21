# Timing and direction later in the same traces

The [24 completed simulations](runs.csv) measure 1,473,354 conditional branches in 12 million instructions per mode. Every recorded lookup passed the independent check of PC, outcome and pre-branch history, including warm-up, for 7,053,960 records in all. Counts below compare the phase encoder with each control. A negative change favors phase.

| Control | Paired cycle change | Cycle wins / ties / losses | Leave-one-out cycle range | Net direction errors |
|---|---:|---:|---:|---:|
| Raw 30 | −0.27379% | 5 / 0 / 1 | −0.42788% to −0.08907% | +266 |
| No age | −0.08152% | 4 / 0 / 2 | −0.17233% to −0.01433% | +267 |
| Period one | −0.24686% | 5 / 1 / 0 | −0.29616% to −0.19195% | −143 |

Relative to raw, phase makes 69,594 errors against 69,328 and saves 14,805 summed cycles. Web alone adds 426 errors while saving 1,347 cycles. Compress saves 10,575 cycles for only 22 fewer errors. Media adds 2,842 cycles and 56 errors. Comparing the [earlier windows](../cbp-time/summary.txt) with the [later ones](summary.txt), the direction of cycle change reverses in five of six groups. Web is the sole group improving cycles in both. These are small effects sensitive to the measured segment and timing trajectory.

Of the 1,473,354 measured history comparisons against no age, 91,279 differ. Phase has 384 fewer errors where histories differ and 651 more where histories are equal. Separate training histories and execution schedules can change a prediction even for equal input keys. This descriptive split cannot identify the causal contribution of an isolated lookup.

## Verification record

All simulation processes completed successfully. The first analysis attempt stopped with a missing policy-4 label in the shared log parser. Extending its in-memory label map allowed validation of the same retained logs. The ancillary warm-up-inclusive table originally reused the measured-region miss totals. It now selects full-run misses alongside full-run cycles. Neither issue changes the measured rows or any simulation.

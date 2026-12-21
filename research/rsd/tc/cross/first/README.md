# How one delayed update reverses a comparison

[Plan](PLAN.md) · [All 61 interventions](interventions.csv) · [Paired means](summary.csv) · [Four short replays](trace.csv) · [Independent audit](../review/README.md)

Suppress just the first mismatched provider's counter and usefulness writes. In 55 affected controls, cycles changed for 25, total errors for 27. For 32, the complete retirement, site and aggregate records agree with suppressing all mismatches. The other 69 controls had no qualifying event, so the first-only comparison reuses them. The intervention is a counterfactual test whose trigger time comes from the baseline. It is unsuitable as a deployable policy.

With the first-only change, literal versus raw cycles move by −0.05656%, −0.15031% and +0.08581% on the 45, nine and eight respectively. The last sign is opposite to the original. Removing rectpack leaves +0.01972% with either the baseline or first-only rule. This program was selected after the all-event result.

## Rectpack

The original lookup of packet 2960 (branch byte PC 5928) hits row 191 and tag 419 in the 16-bit bank. Two cycles later packet 3306 (branch byte PC 6612) installs tag 185 there. The first packet's training arrives 22 cycles after its lookup. Its N would decrement the new occupant from 01 to 00. Suppression leaves 01. A later T increases the two states to 01 and 10, making different predictions possible. The first changed TAGE prediction appears 444 cycles after training in raw, 426 in literal. Both switch from N to T for a baseline T. The replays track the underlying vote. They cannot verify the changed path's delivered direction for this event.

| Training intervention | Raw cycles | Raw errors | Literal cycles | Literal errors | Literal minus raw cycles |
|---|---:|---:|---:|---:|---:|
| Neither or usefulness alone | 399,625 | 7,959 | 398,399 | 7,861 | −1,226 |
| First counter alone, both first writes, or all mismatches | 397,471 | 7,821 | 399,656 | 7,944 | +2,185 |

The counter intervention alone reproduces the reversal. This is causal evidence for these deterministic executions. Later changes span many sites, and their individual costs are inseparable here.

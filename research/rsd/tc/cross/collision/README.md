# Does fixed-address refinement survive sharing?

[Plan](PLAN.md) · [Counts per program](programs.csv) · [Aggregate counts](summary.csv) · [Independent fold calculation](share.cc)

Compare private (packet, key) counters to shared (key only) counters on the exact [service streams](../votes/README.md). Each 17-bit key receives its own counter, even for different tags at the same row. This isolates full-key sharing and excludes replacement. Each entry starts at one of four common values. We recalculate the native two-port formula from the history, check against the captured training key, and match the earlier independent private counts. All images start from fresh maps.

`split` means variant minus raw with private counters. `net` is the same contrast on shared keys. `sharing` is net minus split, so it includes changes in both destructive and constructive interference. Positive differences mean more errors. The `start0to3` fields sum the four starts. Divide by four for the following means.

| W | Feature | Static private change | Static shared change | Adaptive private change | Adaptive shared change |
|---|---|---:|---:|---:|---:|
| 4 | Equality on both wires | −4,850 | −4,850 | −3,664.25 | −3,664.25 |
| 4 | Older bit | −3,260 | −3,260 | +1,738.75 | +1,739.00 |
| 8 | Equality on both wires | −5,565 | −5,560 | −2,088.75 | −2,086.50 |
| 8 | Older bit | −8,032 | −8,062 | −4,708.25 | −4,755.50 |
| 16 | Equality on both wires | −599 | −597 | −442.00 | −443.00 |
| 16 | Row only | −599 | −592 | −442.00 | −448.75 |
| 16 | Tag only | −599 | −591 | −442.00 | −439.50 |
| 16 | Two flags | −2,531 | −2,542 | −302.00 | −374.00 |
| 16 | Placebo | 0 | +579 | 0 | +573.50 |
| 16 | Orientation and equality | −827 | −852 | −547.00 | −816.25 |

This table uses the unmodified exit stream. Both streams and all widths are retained. The placebo is a bijection on each address's native keys. Its shared error increase at W=16 demonstrates that fixed-address equivalence can still change outcomes. Cross-address merging alters Q's static improvement only slightly at all three widths. It does not explain away the gap between isolated counters and the full processor. The [single-branch family](../cycles/README.md) independently shows how a static gain can hurt adaptive prediction.

`orient` uses the [two low tag bits](../audit/SHORT.md) for W=16 to encode orientation and equality, with ordinary Q on smaller widths. Its extra saving on private 16-bit counters is only 105 errors relative to Q. A large share of its shared-table difference depends on the address mapping. It has no measured core speedup in this experiment.

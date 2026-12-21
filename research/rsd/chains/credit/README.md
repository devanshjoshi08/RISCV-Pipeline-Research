# Can the processor learn which load to accelerate?

A propagated label identifies a load and an estimate of how far earlier that load could bring the current result. [Token formation](token.hpp) carries the last-arriving source's label and clips the estimate at competing arrivals and the issue floor. A load can replace the inherited label if its own excess service is at least as large. Plain uses one path. Merge advances inputs with the same dynamic load identifier together. Quant rounds down to multiples of four with saturation at 252. Zero credit removes the label. No branch PC is needed until the result is scored.

[Mathematical review](../leverage/PRIOR.md) explains the information lost by pruning and the cutoff correction. For an estimated advancement k, selected load completion E and decision d, min(k, max(0, E − d − 4)) should never exceed the true advance of this selected load in the fixed graph. The [assertion](token.cc) passed across all four full replays including rounded labels. The model does not guarantee optimal selection, and raw k is unsafe as a benefit estimate. The actual scores below are recomputed using the full graph.

| Selector | Pilot retrospective | Pilot transfer | Reserved retrospective | Reserved transfer |
|---|---:|---:|---:|---:|
| First on latest path | 745,078 | 643,262 | 1,132,119 | 762,293 |
| Longest service | 987,762 | 660,946 | 1,452,446 | 861,917 |
| Plain | 1,017,255 | 679,174 | 1,446,866 | 619,910 |
| Merged | 1,055,053 | 693,722 | 1,452,207 | 621,707 |
| Rounded | 1,049,859 | 694,582 | 1,451,429 | 620,985 |
| Best single | 1,058,263 | 693,030 | 1,489,790 | 642,521 |

Cells sum ideal advances on the corrected calendar. **Transfer fails.** Store only the selected load PC from the prior costly mistake on this branch with execution strictly earlier than current prediction. Match the closest such load on the current latest path, a generous assumption. Include cold, absent and zero-benefit cases. Merged trails longest service by 240,210 ticks in the reserved set. Even the previous exact winner can generalize poorly. The [independent native diagnosis](../transfer/README.md) attributes almost the entire native gap to a missing label after previously short load services in FP. Excluding FP still leaves a loss there.

Each `token` row starts with piece index, exposure and latest-path load count. For terminal, oldest, longest, plain, merged, quantized and best, each five-tuple records direct score, previous label present, previous label found, transferred score and exact identity match. The last three values are uncapped-at-decision token estimates. [Scoring](../verify.py) records lost exposure by cold or missing, absent path, retained, alternate, partial and useless choices. High retrospective agreement cannot issue an earlier memory request. The [next study](../launch/README.md) actually counts those triggers.

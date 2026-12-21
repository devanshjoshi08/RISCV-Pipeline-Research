# Can the processor pick a more consequential load?

**There is a large retrospective opportunity.** Decisions made before the loads execute are a separate question. See the [mechanism test](../credit/README.md) and [address forecasts](../launch/README.md). [Related work and mathematical review](PRIOR.md) identify prior criticality tracking and explain why a single label can lose information.

For each mispredicted conditional with execution at least 32 ticks after prediction, [walk](cone.hpp) all unresolved register predecessors at prediction +4. Keep fetch and the observed waiting time between operand availability and issue fixed for each node. Recompute arrival as the maximum of all inputs and fetch +10. Reproduce the native timestamps exactly before each intervention. For a chosen load take the earlier of its recomputed ordinary finish and four ticks after the later of the decision or recomputed issue. The latter grants even an outstanding miss an ideal response. Preserve other service times. Sum advances in branch execution only. This experiment cannot establish end-to-end acceleration.

| Intervention | Pilot, corrected | Reserved, corrected |
|---|---:|---:|
| Denominator in execution ticks | 2,819,295 | 2,576,385 |
| Prioritize ALU and branch issue | 6,294 | 783 |
| First load on latest-source path | 745,078 | 1,132,119 |
| Every first load across paths | 1,110,701 | 1,212,598 |
| Best single by exhaustive replay | 1,058,263 | 1,489,790 |
| Best single already addressed by decision | 152,635 | 76,282 |
| Greedy pair | 1,478,362 | 1,664,873 |
| All unresolved loads | 2,119,037 | 1,819,853 |

[Path scoring](path.cc) breaks input ties toward the younger dynamic producer. The terminal **set** stops at the first load on each route. A terminal on one route can be upstream on another. The single baseline follows only the last arriving operand. Greedy holds the best single then tries every second eligible load. It need not maximize the pair. The joint-only count requires ≥8 ticks of all-load gain with <2 from any single load. This count falls from 923 to nine across the two sets. Advancing every first load passes the pilot criterion and misses breadth in reserved data. The best single and greedy pair pass both [plans](PLAN.md) for retrospective headroom.

The compressed `path` row contains sequence index, duration, graph size, terminal count, candidate count, addressed candidate count, first, oldest, all terminals, all nonterminals, best single, best nonterminal, best addressed, greedy pair, all loads and ALU/branch priority. A load is addressed here at observed issue +1. The timing model omits memory dependence edges, dynamic issue contention, changed cache state, speculation feedback and overlap with other stalls. A useful result requires a request issued in time on a real load. See the [independent replay](../audit/README.md).

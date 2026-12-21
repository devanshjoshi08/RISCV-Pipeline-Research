# Early comparison at load selection

**Stop before adding a bypass.** Of 65 programs outside the timing pilot, two reached the prespecified rate of 0.5 promising cases per thousand. Pooled incidence after removing rectpack, the largest contributor, was 0.090 per thousand. The [plan](PLAN.md) required eight programs and 0.25 pooled. All signals are from an unchanged core. No cycle savings were measured.

| Direct load direction misses | Pilot, 3 images | Other 65 | All 68 |
|---|---:|---:|---:|
| All with producer ≤32 instructions away | 53,969 | 54,413 | 108,382 |
| Inputs ≥2 ticks before EX | 46,169 | 47,939 | 94,108 |
| Inputs ≥3 ticks before EX | 4,240 | 8,544 | 12,784 |
| ≥3, branch rename and other operand precede data selection | 3,100 | 6,180 | 9,280 |
| Same and nonadjacent | 2,499 | 5,062 | 7,561 |
| Same and distance >3 | 292 | 3,552 | 3,844 |
| Same and distance >4 | 286 | 2,839 | 3,125 |
| Same and distance >8 | 0 | 2,022 | 2,022 |

The last three distance tests follow the [prior-art review](PRIOR.md) and were added after the primary decision. Instruction distance does not reveal the actual issue or dispatch group. Among the 2,839 cases beyond four in the expansion, 2,787 name a nonzero second register. Most require routing a second operand. Both comparison in the load unit and nonadjacent load tracking have precedents.

Inputs mean the maximum tick of branch rename, other result and load selection. `wb` uses the registered bus. `strict` requires the first two events strictly before selection. `zero` uses architectural x0 and `ready` uses the observer's rename availability bit. A two-cycle path needs a three-tick lead for strict improvement. A very fast comparator could exploit more cases, but [RTL review](FEASIBILITY.md) identified separate issue admission, target availability, duplicate redirection and replay constraints. A comparator attached to the issued branch cannot claim events that required binding the operands before issue.

[Results](programs.csv) · [Retiring event records](events.csv.xz) · [Pilot](../timeliness/README.md). Run `python3 -B check.py` here. All 68 complete ordinary logs were byte-matched before recording. The join checks every dynamic miss, selected load, the 53,969 pilot records and all architectural denominators. The offline check uses archived events and the original miss lists. To recollect use the [guide](../README.md).

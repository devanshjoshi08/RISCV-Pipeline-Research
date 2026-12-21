# Which late branch operands can be recomputed?

**Stop the short integer route.** The [plan](PLAN.md) required coverage of at least 10% of expensive-miss ticks pooled and in four of six categories. Across both schedules and both sets, no expensive miss qualified at prediction or four ticks later. The longest qualifying miss at +4 took 30 ticks. This conclusion depends on the 32-tick cutoff and the operation budget.

## Measurement

The [instrument](build.py) records the pinned CBP 2025 simulator's correct-path pieces under TAGE-SC-L. Each window warms for 400,000 instructions and measures two million. The pilot uses two windows per category from one archive member. [Reserved](../inputs/SELECTION.md) uses one different member per category. Members may share code.

For prediction F and execution X, a conditional mistake is expensive when X − F ≥ 32. Weight each by X − F. The simulator's wrong-path charge can exceed that age. [census.cc](census.cc) links register inputs to the latest program-order writer, ignoring register 65 and invalid inputs. [Slice](timing.hpp) visits **all** sources recursively, stopping at producers complete by the deadline. A pure slice has all inputs ready or needs at most four distinct unresolved class-0 producers. Unresolved loads end a path. Unknown writers, excessive size and other classes take precedence over load counts. Single and multiple count distinct load pieces.

| Profile | All misses | Pure at +4 among all | Expensive misses | Expensive ticks | One load | Multiple loads | Other or unknown | Latest path reaches load, tick share |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [Pilot stock](../pilot/frontier_summary.csv) | 74,257 | 6,722 | 16,015 | 2,820,888 | 2,443 | 6,279 | 7,293 | 98.06% |
| [Pilot corrected](../pilot2/frontier_summary.csv) | 74,277 | 6,738 | 16,012 | 2,819,295 | 2,444 | 6,282 | 7,286 | 98.08% |
| [Reserved stock](../reserved/frontier_summary.csv) | 69,342 | 3,681 | 20,889 | 2,574,605 | 5,338 | 14,884 | 667 | 99.85% |
| [Reserved corrected](../reserved2/frontier_summary.csv) | 69,451 | 3,667 | 20,895 | 2,576,385 | 5,344 | 14,877 | 674 | 99.83% |

The last column follows one path through the latest finishing parent, breaking ties toward the younger writer. It overlaps every expensive slice class. It identifies a late load somewhere along that path. It cannot attribute the delay to load service. The single-load `room` diagnostic allows dependent arithmetic to overlap load service, so even its corrected totals of 359 and 787 ticks are optimistic. The trace lacks exact operations, operand capture and speculative execution. Repeated shapes were not evaluated after the coverage failure.

The [lane audit](../audit/README.md) found overbooking in the stock resource calendar. [Corrected runs](../scheduler/PLAN.md) repair calendar growth and guard each source separately. [rf.cc](rf.cc) found zero affected source checks in these windows. Timing and miss counts changed, with no decision reversals.

Run from this directory to check both studies against the archived observations and compare schedules.

```sh
for p in pilot pilot2 reserved reserved2; do python3 -B ../verify.py "$p" || exit 1; done
python3 -B ../scheduler/check.py
```

# Loop predictor feedback timing

This correct-path direction experiment isolates how long a predictor must wait for an earlier branch outcome. It uses all [26 RV32 programs and the preselected shuffled cnt image](inputs.csv), with a cold start, zero discarded branches and a separate run per image. The last image is a sensitivity test on one existing program. No execution speed or implementation cost follows from this trace study.

## Principal comparison

Each cell gives a sum of conditional errors on the eight new programs. Main delay is the number of following architectural instructions during which a training event remains unavailable. Full raw and full phase each use the original 4,096-bit [CompactTage](../compact/README.md) and a 30-bit history. The remaining columns use a reduced 3,584-bit raw table and the [512-bit loop adjunct](../compact/loop.md). The main delay is fixed within every row. The adjunct uses either immediate updates or the matched delay. Same-edge forwarding makes only the event at that exact boundary visible. The guard instead falls back to the reduced predictor when an earlier instance of the same PC awaits training.

| Main delay | Full raw | Full phase | Immediate loop | Matched loop | Forward loop | Guard loop |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 21,433 | 18,445 | 17,401 | 17,401 | 17,401 | 17,401 |
| 4 | 21,449 | 18,456 | 17,411 | 20,649 | 19,856 | 19,983 |
| 8 | 21,484 | 18,498 | 17,437 | 20,852 | 20,852 | 20,036 |
| 12 | 21,450 | 18,449 | 17,490 | 21,794 | 21,669 | 20,911 |
| 16 | 21,490 | 18,493 | 17,518 | 22,380 | 22,051 | 21,015 |
| 24 | 21,624 | 18,579 | 17,578 | 23,141 | 22,851 | 21,172 |

At main delay 16, varying loop feedback from immediate to matched adds 4,862 errors. At loop delay 16, varying main feedback from immediate to 16 adds 118. In this case 1,435 of 1,469 harmful overrides occur while a previous same-PC event is pending, as do 70 helpful overrides. Declining all such votes reverses only part of the difference. Delayed counts can also miss opportunities by failing to override, or influence the current state through prior delayed updates. On the original 18 programs at main delay 16 the guard does better than full phase, 26,418 versus 29,623 errors. On shuffled cnt the trace comparison gives exactly 4,827 errors for every option at main delay 16, despite the observed full-core regression in [the cnt audit](../audit/e23.md).

The immediate adjunct wins on six of eight new inputs at main delay 16, ties on recursion and loses on stringsearch1. With matched delay it wins on qrduino alone. In contrast, qrduino supplies over 80% of both full phase and immediate loop errors in that row. The [summary](summary.txt) includes all three cohorts, both independent delay axes, matched phase plus loop and the per-program row to expose this concentration.

## Measured schedules

The [E19 timestamp archive](../e19/observations.txt.xz) provides two fixed schedules for 432,147 retired conditional lookups in the first eleven programs. B19 records recover each lookup's read cycle as key divided by two, rounded down. T19 supplies its actual service edge. The extraction checks keys, PCs and outcomes against every architectural branch and discards services with no retirement. An event becomes visible after its service edge. Same-edge forwarding relaxes the strict inequality for the adjunct alone. Two orders are tested.

* The observed order trains each surviving event on its own recorded edge.
* The prefix order releases the longest ready program-order prefix. An earlier unavailable branch holds younger events. This projection permits several to become visible together when the gap closes.

The two rows per source use the same measured cycle delays. The means are 14.947 cycles for hybrid and 14.972 for global. These are cycles from lookup to recorded service, distinct from fixed architectural-instruction delays. The effective lag at a lookup counts earlier instances of its own PC still awaiting training.

| Source and order | Lookups with lag | Mean lag | Max lag | Full phase | Immediate loop | Matched loop | Forward loop | Guard loop |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Hybrid observed | 246,539 | 1.689 | 11 | 16,532 | 16,039 | 20,390 | 20,388 | 17,030 |
| Hybrid prefix | 249,089 | 1.726 | 11 | 16,582 | 16,086 | 20,579 | 20,576 | 17,080 |
| Global observed | 240,510 | 1.655 | 9 | 16,520 | 15,978 | 20,246 | 20,239 | 16,868 |
| Global prefix | 243,131 | 1.690 | 12 | 16,559 | 16,026 | 20,468 | 20,452 | 16,934 |

The recorded schedules came from earlier RSD hybrid and forced-global executions. Holding each one fixed isolates information availability. This replay cannot reproduce the timing, speculative paths or service stream that the alternative predictor itself would induce. The immediate control has perfect knowledge of all preceding correct-path outcomes. It is an optimistic feedback assumption, with no guarantee of a mathematical lower bound on errors. The guard also assumes exact knowledge of pending retired instances at prediction. A real speculative adjunct can forward predicted counts and recover from a wrong guess. Establishing its behavior needs an independent live-core test.

## Reproduction

Use Python 3.11 or newer, a C++17 compiler and a little-endian host. Supply the scratch root containing trace0, exttrace, trace-unseen and trace-pair-b as emitted by [trace.py](../e18/trace.py). The runner builds one serial executable in a temporary directory and checks 312 shared results against the independent [length sweep](../lengths/counts.csv).

```sh
python3 -B run.py /tmp/rsd-e18
python3 -B report.py | cmp - summary.txt
xz -dc counts.csv.xz | head
```

[feedback.cpp](feedback.cpp) varies each component independently over delays 0, 4, 8, 12, 16 and 24. A fixed-delay training event from ordinal i is visible to a later lookup j if i + delay < j, or i + delay ≤ j with bypass. No current outcome enters its own prediction. Both models always train, including when the adjunct abstains or overrides. History advances immediately on past conditional outcomes only. The phase encoder is the frozen 30, 22, 2, 1 variant. The reduced base matches the E23 implementation including its nine-bit PC fold. The two predictor components have independent state, so their precomputed outputs can be combined at each lookup. The frozen API reselects the provider during training using the saved prediction history.

[counts.csv.xz](counts.csv.xz) has 3,399 rows. Each fixed-delay image contributes 11 × 11 combinations because bypass and no bypass coincide at zero. Each measured schedule contributes two orders and three adjunct timing assumptions. The adj_raw and adj_phase counts use the 256-entry base, while raw and phase use 512. Saved and cost count overrides that change a wrong answer to right or vice versa. Pending subsets use exact same-PC availability. Guard errors equal adj_raw plus pending_saved_raw minus pending_cost_raw. [delays.csv](delays.csv) contains 385 rows of timing and occupancy, including pending_pc lookups, total outstanding instances summed across lookups in sum_pc, and measured cycle totals. The fixed-delay rows leave cycle fields zero. The default reproduction checks all retained tables. The optional --save switch regenerates them after validation.

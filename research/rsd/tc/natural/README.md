# Do the diagnostic patterns occur in application traces?

**The raw-history ambiguity occurs in all three groups. The particular one-bit collision behind the proposed wiring changes never occurs within a measured episode.** This is a retrospective test on the same conditional streams as the [rotation check](../rotation/README.md). It covers 26 earlier RV32 programs, 11 newer RV32 programs and [57 x86 windows](../regions/README.md) from 16 previously studied programs. Windows receive their own resets and 500,000 instructions of warmup. Counts are pooled, including when a program has multiple windows.

| Group | Measured conditionals | Eligible exits | Raw twins | Twin one period earlier | Raw misses on twins | P12 misses on twins | Net fewer misses on twins | Net fewer misses overall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Earlier RV32 | 1,621,166 | 7,033 | 6,823 | 6,636 | 6,821 | 1,564 | 5,257 | 5,521 |
| Newer RV32 | 1,694,191 | 2,142 | 986 | 826 | 985 | 425 | 560 | 809 |
| x86 | 15,326,767 | 19,695 | 15,717 | 9,496 | 15,683 | 11,218 | 4,465 | 4,605 |

These are paired predictions from immediate training on the correct path. The counts locate the changes in errors. They cannot assign cause to individual mechanisms because earlier changes also alter allocation, training and interference. The [RSD runs](../run/) have different timing and speculation.

## Transfer to speculative execution

For the 11 newer RV32 programs we matched those same conditional ordinals to [both archived RSD runs](../run/rtlnew.csv). Every PC and actual direction agrees across the two executions and with the independent architectural stream. The histories and predictions below come from the simulator's SITE records at those ordinals.

| Retired subset | Count | Immediate raw | Immediate P12 | RSD raw | RSD P12 |
|---|---:|---:|---:|---:|---:|
| Exits with a raw twin | 986 | 985 | 425 | 734 | 681 |
| Other eligible exits | 1,156 | 721 | 131 | 307 | 362 |
| All remaining events | 1,692,049 | 52,850 | 53,191 | 57,978 | 58,259 |
| Total misses over all subsets | 1,694,191 | 54,556 | 53,747 | 59,019 | 59,302 |

Of the 986 first-row exits, 275 still have the same logged raw history as the closest twin, 980 have distinct logged P12 histories, and 271 meet both conditions. Rechecking every earlier twin in the episode gives the same 275 and 271 counts. Only 184 closest pairs have all four histories identical to the immediate replay. At the 271 exits where the distinction persists, raw misses 271 and P12 misses 270. Most of the 53 net corrections on twin exits thus occur where the particular distinction no longer holds across runs. In picohttp, just one of 576 closest pairs retains raw equality. Its 530-miss immediate improvement on twin exits falls to 46 misses saved on RSD.

The [paired results](rsd.csv) report history comparisons only on the twin rows. The final two columns count RSD misses conditional on at least one twin retaining both equality in raw and separation in P12. The runs steer their own speculation, so this is an association across observed histories. It cannot estimate the effect of changing just one prediction while holding the trajectory fixed.

## What qualifies

At event i let n be the length of the longest suffix of preceding directions with period 12. A mismatch with the direction twelve events back resets the length for the next event to 12. A continuation increments it. The pre-event length is counted separately from the actual saturating encoding. An **eligible exit** is a measured mismatch after 30 ≤ n ≤ 157 with an observed preceding boundary at i−n−1. This excludes left-censored runs that start at reset. Longer runs are counted separately. This band does not cover every distinguishable case when p > 1. The least period p of the intact suffix divides 12.

A **raw twin** is an earlier measured event in [i−n, i) with the same PC and the same 30 preceding directions as the exit, but with the opposite next answer. P12 presents distinct words on every such pair observed. Each exit contributes at most one count. Every counted exit has a twin in the last twelve events and one with 30 preceding directions fully inside the run. These need not be the very same twin. The columns `lag_p` and `lag_12` require exact distances p and 12. Two x86 exits also have a twin during warmup. Warmup events train the predictors and contribute history but never enter the measured pairs.

The [synthetic episodes](../diagnostic/README.md) require more regularity. The field `aligned_length` checks only that p divides n+1. For `stationary` we require two consecutive complete measured episodes of the same length with the same aligned direction word, exit answer and exit PC, each with an observed left boundary. This occurs 557, 0 and 94 times in the three groups. Of these, 557, 0 and 66 have a raw twin. The `strict` count also requires the same PCs throughout both episodes, either a single PC or one distinct PC per phase. Only one such exit occurs, in leela at period 3 with distinct phase PCs. This test of two adjacent episodes cannot establish long-term stationarity.

## Where the gains occur

The [period table](periods.csv) separates constant and alternating suffixes from the longer periods. At p in {3, 4, 6, 12} there are 1,798, 790 and 9,792 twin exits respectively. Raw minus P12 misses on these exits are 1,238, 543 and 3,798. Dijkstra accounts for 1,140 of the first difference, picohttp for 530 of the second, and mcf and x264 together for 3,516 of the third. The [program results](programs.csv) include every program, including zero occurrences. The [site table](sites.csv) lists all 229 program and PC pairs with at least one twin. PC identifiers follow the respective extractors, including the x86 alignment transform. The x86 conditional classification is heuristic.

The [summary](summary.csv) also reports exact static lookup error minima per input, summed across inputs. For every (PC, key) use the less frequent answer's count, then sum across keys. Using raw history and P12 respectively gives 19,031 and 13,317 errors in earlier RV32, 36,453 and 35,591 in newer RV32, and 332,170 and 327,234 in x86. The `best_fold`, `best_wire6` and `best_mix5` columns apply the corresponding 14-bit longest-bank fold to P12 while retaining the full PC. These hindsight optima exclude cross-PC conflicts, other banks and time-varying state. They do not bound the measured learner.

## What the wiring could repair

For each eligible exit check all earlier measured events in its intact suffix with the same PC and the opposite answer. A fold conflict requires distinct P12 words with equal longest-bank index and tag at that PC. The original fold has just four such exits, all at the same phase as their earlier counterparts. One in huffbench is predicted correctly, three in mcf incorrectly. Both wiring changes remove the three mcf conflicts and retain the huffbench conflict. Wire6 introduces one further conflict in picojpeg and mix5 three in qrduino. **None of the eight predictions changes across the three P12 variants.** The table mapping affects other events across the trace.

The [specific witnesses](../parity/REWIRE.md) have an earlier P12 word equal to the exit's raw word with just bit j flipped. The exit lengths n and offsets j are (93, 0), (93, 14), (125, 13), (141, 12), (155, 9) and (156, 8). The `special_mask` field sets bit j for the same-phase conflict at offset j from the start of this run. No such event occurs. Ten exits have n = 156, nine in bubblesort and one in picojpeg. All four learners miss all ten without a same-run conflict.

Searching the entire earlier measured window for the same PC, opposite answer and exact one-bit word gives 36 x86 exits. The `any_mask` field sets the corresponding bit. There are 33 cases at (93, 14), two at (141, 12) and one at (125, 13). Raw, P12, wire6 and mix5 miss all 36. This broader query imposes no residence, phase or intervening-training condition. The [rare cases](collisions.csv) cover these searches, all n = 156 exits and all three folds' same-run conflicts. Thus this sample shows no direct accuracy benefit at the named collision events. Changes elsewhere can still affect total accuracy.

## Reproduction

Run from this directory with Python 3.10 or later, a little-endian host and C++17. Supply the three sources used by [rotation](../rotation/run.sh) and a fresh output path.

```sh
python3 -B run.py "$rv_root" "$new_br_dir" "$x86_br_dir" "$out"
for f in *.csv; do cmp "$f" "$out/$f" || exit 1; done
```

The first path contains trace0, exttrace and trace-unseen. The second contains the 11 files from [decode.py](../rotation/decode.py) and the third the 57 extracted x86 files. [Input hashes](inputs.csv) identify all files. The script checks every RV32 PC and direction stream against the archived RTL output or the independent RV32 audit, and every x86 file against the regional manifest. No trace files are redistributed.

The [scanner](scan.cpp) derives P12 from the uncapped length and raw history, checking each word against [PhaseUnion](../theory/union.hpp). It reuses the 4,096-bit [serial learner](../../compact/tage.hpp) and implements the two modified folds directly from their column maps. The [runner](run.py) checks all 376 input and model miss counts against the rotation and parity tables, and tests 30 synthetic streams including both polarities of every one-bit witness. The [length table](lengths.csv) includes empty bins. Inputs, programs and summary tables use `raw`, `p12`, `wire6` and `mix5` for whole-stream measured misses. Fields ending in `_miss` count just eligible exits. The `twin_fixed` and `twin_lost` fields count opposite prediction changes on twins relative to raw.

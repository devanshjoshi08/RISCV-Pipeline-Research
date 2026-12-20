# Does E23 hold up against other history lengths?

**The gain over plain compact TAGE survives changing the schedule. The RV32 advantage shrinks against an equal-storage loop predictor with immediate updates.** In both transfer groups, every tested 30-bit schedule improves in mean accuracy with E23 under both feedback assumptions. The strongest concern for publication is how much of that improvement duplicates a conventional loop predictor.

[Plan](DESIGN.md) · [Input digests](inputs.csv) · [Full counts](counts.csv) · [All comparisons](summary.csv) · [Paired default results](primary.csv)

## Default schedule

The table gives equal-program mean conditional misses per thousand measured instructions. Each pair gives immediate / 16-instruction TAGE feedback. Loop counters see the actual outcome immediately in both cases. A positive benefit means fewer errors. The last column removes the largest immediate benefit from the raw versus phase comparison.

| Cohort | Raw | E23 | Raw + loop | E23 + loop | Immediate E23 wins / ties / losses vs raw | Benefit without best |
|---|---:|---:|---:|---:|---:|---:|
| RV32 development, 18 | 6.100 / 6.146 | 5.860 / 5.897 | 5.163 / 5.215 | 5.106 / 5.141 | 8 / 10 / 0 | 0.186 |
| CBP development, 6 | 5.906 / 5.945 | 5.863 / 5.901 | 6.272 / 6.326 | 6.209 / 6.260 | 5 / 0 / 1 | 0.018 |
| RV32 transfer, 8 | 5.158 / 5.173 | 4.232 / 4.243 | 3.951 / 3.983 | 3.996 / 4.032 | 6 / 2 / 0 | 0.562 |
| SPEC trace transfer, 20 | 3.137 / 3.172 | 3.083 / 3.119 | 3.264 / 3.309 | 3.246 / 3.291 | 5 / 11 / 4 | 0.022 |

* On new RV32 inputs the raw loop control beats E23 alone on seven programs and ties once with immediate feedback. With delayed TAGE feedback it wins six, ties once and loses once. Adding phase to that control costs 0.045 / 0.049 MPKI on average, driven by qrduino. Other 30-bit schedules give small benefits of 0.009–0.015 MPKI when adding phase to the loop control.
* Cover, expint and duff contribute 90% of the sum of immediate RV32 transfer gains over raw. For the SPEC prefixes, pop2 contributes 62%. The median SPEC improvement is zero. The default raw loop control gives up half the bimodal counters. On these prefixes shrinking the base alone raises immediate MPKI from 3.137 to 3.362, then adding the loop adjunct recovers 0.098. Comparing only against that control would overstate E23's novelty.
* The age-disabled default scores 5.153 / 5.174 on RV32 transfer and 3.116 / 3.151 on SPEC. Some SPEC benefit survives without the duration field. This control still changes the high bit for short periodic suffixes.

## Schedule and state controls

[The screen](screen.cpp) tests 52 streams, 15 combinations of encoding and lengths, three table organizations and two feedback distances. The [generator](generate.py) preserves the [original](../compact/tage.hpp) indexing, tags, allocation and selector. It uses 64-bit inputs and folds all chunks, including the highest bit. A 4,096-bit predictor has 512 base counters. A 3,584-bit diagnostic halves that base. A 512-bit [loop adjunct](../compact/loop.hpp) restores the budget. Longer raw histories add 34 bits to each direct checkpoint. No lookup delay, recovery or cycle cost is modeled.

With immediate feedback, E23 saves 0.814–0.926 MPKI across the four 30-bit schedules on RV32 transfer and 0.045–0.054 on SPEC. All three 64-bit raw schedules with full base trail default E23 on both transfer groups. One 64-bit schedule (2,6,20,64) reaches 5.500 on development RV32, beating E23's 5.860. The CBP effect reverses for the (1,3,10,30) schedule, costing 0.008 MPKI immediately. These fixed comparisons do not cover every length, fold or capacity.

## Why a phase benefit can move between branches

Only the longest bank sees different history words directly in this sweep. Its 14-bit XOR fold cancels two identical chunks of any period-two 30-bit word. Age occupies bits 22–28. Folded bit zero mixes age bit 28 with a pattern bit. At fixed PC the 128 ages are distinct within each pattern, yet the four patterns' 512 extended words produce 256 index-and-tag pairs. The short-pattern words produce the same set. The screen exhaustively checks this property. Recovering 29 outcomes from a checkpoint does not imply a unique predictor key.

On deepsjeng, 83 measured history words differ but 16,029 predictions differ. Only one of those differing predictions has a different current history word. Earlier updates and warm-up can change the later table state. This is a descriptive partition. The [post hoc test](ALLOCATOR.md) varies the initial replacement sequence and how it advances. Under four starting offsets, deepsjeng changes by +329, +45, −407 and −307 misses. Leela and qrduino also switch signs. Synchronizing draws by instruction-stream conditional ordinal still permits sign changes. Across all eight perturbations the RV32 transfer mean improves by 0.849–0.926 MPKI and the SPEC mean by 0.049–0.071. See [perturbation counts](allocator.csv) and [summaries](allocator-summary.csv).

## Prior art and scope

[Seznec §2](https://jilp.org/cbp2014/paper/AndreSeznec.pdf) refines geometric schedules and [Ros §2.1](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/cbp2025-final2-Ros.pdf) tests alternative sequences. [Neuro-PPM pp. 5, 9](https://jilp.org/vol9/v9paper8.pdf#page=5) uses global and local run-length encodings. [An extended pattern cache](https://patents.google.com/patent/US20060095749A1/en) handles runs beyond register length, and [Qualcomm Figs. 3–4](https://patents.google.com/patent/US8904155B2/en) puts loop counts in branch history. [BrIMLI and TaIMLI](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/cbp2025-final37-Seznec.pdf#page=3) exploit iteration counts tied to branch or target regions.

The [earlier review](../literature/history-encoding.md) and a further targeted search found no exact precedent combining suffix-selected reuse, recovery of the newest 29 outcomes from 30 bits and immediate restoration on exit to a nonmatching suffix. This is a narrow candidate contribution. The measurements leave the physical cost and sensitivity to hash design open.

## Reproduction

Set SRC to the directory containing trace0, exttrace, cbp-traces and specbranches. Set NEW to the [unseen batch](../unseen/README.md) directory with the checked hex files and references. Use absolute paths, C++17 and Python with Unicorn. The [CBP](../external/reader.md) and [SPEC](../champ/SELECTION.md) inputs are trace prefixes. Their results do not represent full benchmark scores.

```sh
out=$(mktemp -d /tmp/rsd-lengths-XXXXXXXX)
sh reproduce.sh "$SRC" "$NEW" "$out"
```

[The scorer](score.py) validates all 52 input digests, matches 264 existing E23 rows and 48 E22 loop rows, and checks the default paired counts in the separate allocator executable. In the comparison CSV, deltas equal the row's MPKI minus the named reference. Raw matched holds schedule, model and delay fixed. Raw default and phase default use full-base (2,5,12,30) at the same delay. Loop saves and costs compare against the same reduced base without overrides.

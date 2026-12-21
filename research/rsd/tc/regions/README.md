# Independent regions of known x86 programs

[Protocol](PLAN.md) • [Trace source](https://zenodo.org/records/10960004) • [All contrasts](summary.csv) • [Independent computations](../review/regions.txt)

Test all remaining 57 compressed files, 16 programs, 171M instructions including warm-up and 142.5M measured. These are selected execution regions of programs already examined, **not 57 independent benchmarks**. File names and SHA-256 over the fetched prefixes are in [sources.csv](sources.csv). [Manifest](manifest.csv) records the decompressed window and extracted-event digests. Each of the 95 windows in the combined analysis has a distinct digest, which does not rule out partial overlap. Do not redistribute traces. Use the record's terms and credit Dimitrios Chasapis. The [existing extractor](../../champ/convert.py) infers conditional branches from register operands, then shifts the byte address left by two for the aligned predictor API. No within-window static PC collisions were found. This heuristic is not an ISA decoder.

## Interpretation

Negative values mean fewer misses. MPKI here uses measured **instructions**, not just conditionals. Each program gets the mean over its windows, then programs get equal weight. For the 57 new windows only, period 12 versus raw gave the following results.

| Bits in table | Update delay in instructions | Total miss difference | Mean MPKI difference | Programs improved / tied / worse |
|---:|---:|---:|---:|---:|
| 4,096 | 0 | −4,605 | −0.02658 | 8 / 2 / 6 |
| 4,096 | 16 | −4,784 | −0.02874 | 10 / 2 / 4 |
| 8,128 | 0 | −4,571 | −0.02820 | 10 / 3 / 3 |
| 8,128 | 16 | −4,846 | −0.03051 | 11 / 2 / 3 |
| 16,192 | 0 | −4,222 | −0.02723 | 12 / 3 / 1 |
| 16,192 | 16 | −4,446 | −0.02929 | 14 / 2 / 0 |

At 4,096 bits and zero delay the region-weighted mean improves by 0.03232 MPKI, the median program by 0.0006. Among 717,419 raw errors the reduction is 0.64%. Omitting x264 and bwaves leaves 0.00763 fewer misses per thousand instructions on average. The advantage relative to P2 or the marker alone reverses when the two strongest contributors to each contrast are removed. The advantage against a dedicated loop table reverses on omission of leela alone. P12 alongside that loop table reduces total errors by 3,483 versus the raw loop configuration, yet seven programs lose and five improve. The larger union through 12 gives a bigger gain at the lowest budget and a smaller one at the highest. All measurements are deterministic. These sensitivity checks do not imply significance or new-program generality.

## Model

[Run](run.py) specializes the [E28 model](../../e28/study.cpp) with equal tables and update schedules. `t` denotes plain compact TAGE. `l` dedicates 512 bits of the same budget to a [three-way loop predictor](../../compact/loop.hpp), evicting 256 two-bit base entries. It sees the true preceding outcomes immediately, even at the longer main-table delay. All models see perfect-path history immediately, without branch target misses, speculative repair or wrong-path training. The suffix is always 30 bits. [Modes](../run/PLAN.md) 30, 31, 32, 35, 37, 38, 39, 40 and 41 select raw, P2, P2 marker, split run count, run history, P12, P12 marker, union through 5 and union through 12.

[Middle](middle.csv) contains the new measurements. [Earliest](earliest.csv) and [latest](latest.csv) are reruns of the two prior samples, including additional modes. All 2,280 common error counts matched. [Score](score.py) verifies the grid and previous anchors before comparing. See [the independent checks](../review/README.md). No CPU speed estimate follows from these traces.

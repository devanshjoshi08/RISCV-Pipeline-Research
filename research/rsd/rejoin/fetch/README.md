# Reusing instruction bytes after a direction correction

**Stop at the [prespecified screen](PLAN.md).** Seven programs across three cohorts reached the individual floor, but the pooled timing proxy was 0.086847% of observed cycles. Removing Fannkuch, the largest contributor by capped ticks, left 0.069451%. The required floors were 0.25% and 0.10%. All 68 workloads were already exposed.

| Surviving direction mistakes | Events |
|---|---:|
| Retired as an actual direction error | 251,258 |
| Any killed word reappears among first eight resumed instructions | 136,800 |
| Exact target PC and instruction word present | 77,964 |
| Target and next sequential word form a pair | 62,784 |
| Pair fits eight recent rename slots, one fetch ID, same 16-byte block and allowed opcodes | 13,208 |
| Also free from competing or adjacent redirects | 13,041 |
| Also at least two ticks of local lead to first resumed rename | 10,474 |

Separately, 34,298 target words fit the eight-slot limit without requiring a pair. Across the first eight resumed words, 792,742 matched prior squashed PC and instruction bits one-to-one within a redirect. The windows can overlap. These counts do not imply the corresponding fetch requests can be eliminated.

The [observer](probe.hpp) reads branch selection, rename and retirement signals from the unchanged loop-equipped SoomRV model. The selected cause must identify a conditional and its instruction must retire as a direction error with the observed correction target. The 275,494 selected conditional redirects include 24,236 with no such retirement by cutoff. On the scoring events all 5,255,383 captured younger valid rename slots passed the instruction metadata checks. Rename outputs on the selection tick are excluded. The buffer counts age among **all** recent rename outputs, retaining only live younger slots killed at this redirect.

For a redirect at B, the earliest hypothetical byte supply is B+2. We allow the next two observed front-end advances outside replay and stalls, then credit rename on the next tick. Exclude simultaneous redirect requests at resolution, a selected redirect immediately before B and any subsequent redirect through first resumed rename. Count only the first resumed rename and cap lead at three ticks. The 27,017 credited ticks on 31,108,619 observed cycles are an optimistic local refill proxy. Both instructions would still be renamed and executed. No register values, mappings, branch votes or existing results are reused. The model assumes immutable code and available delivery bandwidth and omits predictor state allocation, replay perturbations, competition with normal fetch and downstream effects. No IPC benefit was measured.

## Checks

Run `python3 -B check.py` here to verify all [programs](programs.csv) and [totals](summary.csv). The [compact archive](records.json.xz) stores a header, a SHA-256 over one-based retired ordinal, PC and selection tick triples, a raw output digest and per-miss target, flags, overlap counts and timing deltas. The checker reconstructs the triples from [retirement logs](../../horizon/load/captures.tar.xz) and the [earlier execution timings](../../chains/rv/evidence.json.xz). Original observer logs were byte-identical to prior per-site logs on all images.

[run.py](run.py) records the generation procedure using the [matched model](../../tc/cross/window/build.sh), fresh scratch directory, previous bypass log directory and the four original input directories in cohort order. It relinks the passive [observer harness](build.py). The archived checker requires no simulation.

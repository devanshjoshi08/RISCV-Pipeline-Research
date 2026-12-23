# CPU work and scheduling test

The [causal audit](CAUSAL.md) and [cost protocol](COST_PLAN.md) are separate. This test uses actual FP32 decoder arithmetic and measured Apple M5 forward times on one BLAS worker. It projects the cost of schedules from the PI's held-out 12-lane code-ID experiments. The ratios below exclude verifier, RNG, compaction and setup costs. No audio, throughput or end-to-end result is claimed.

## Why compare several layouts?

A native one-row Accelerate projection with transposed operand metadata took a distinct reduction path and did not match the archived logits. For one probe it changed 16,036 of 16,384 output values, despite an unchanged top choice. Forcing the sequential reference to evaluate two rows was an expensive way to align the arithmetic. The synthetic check in order.cc instead showed that transposing the weights once at load time and passing two ordinary operands produced identical reduction order on these shapes. That restored the exact singleton control. A preliminary BLAS-only run suggested potential speedup for four-request batches. It was necessary to challenge that baseline as well.

A narrow ARM NEON implementation stores groups of 16 output channels with the original FP16 coefficients and executes ordered FP32 FMA operations. Every coefficient is checked for lossless conversion. The final benchmark interleaves the narrow layout and transposed FP32 BLAS arms, holding both in memory to randomize their order. Use one layout per shape selected on repetition zero at three context starts. Report the remaining three repetitions at each of those starts. Across 192 calls, all 25,559,040 tested output values matched the archived target exactly.

## Observations

| Requests | Evaluated rows per request | Sequential or selected forward ms | Full-support block versus sequential | Strongest other policy | Block at top 50 |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 12.67 | 1.000 | 1.000 | 1.000 |
| 1 | 2 | 17.76 | 0.884 | 0.890 | 0.825 |
| 1 | 4 | 28.03 | 0.664 | 0.659 | 0.608 |
| 1 | 6 | 44.36 | 0.420 | 0.434 | 0.368 |
| 4 | 1 | 28.44 | 1.000 | 1.000 | 1.000 |
| 4 | 2 | 46.11 | 0.764 | 0.769 | 0.713 |
| 4 | 4 | 51.66 | 0.812 | 0.805 | 0.743 |
| 4 | 6 | 60.98 | 0.691 | 0.713 | 0.605 |

A ratio above one would favor speculative scheduling. Ratios use the median of the paired per-call time ratios times 32 divided by mean passes, including the padded last call. The strongest competing policy for full support by pass count was tree-shared at width 2, tree-heads at width 4, and tree-tree at width 6. For top 50 the best competitor changes. See selected_schedule.csv. Simple lockstep at four requests worsens the full-support block estimates to 0.717, 0.746 and 0.597, respectively.

These measurements weaken the CPU opportunity under the tested schedule. In particular, the earlier BLAS-only apparent gain at four requests largely reflected an expensive baseline for a narrow projection. An alternative kernel, a different model, a different schedule or another processor can alter the outcome. The test includes no preemption control. Host-load variation was substantial between runs, motivating the paired final comparison. As model rows 1, 2 and 4 use one prepacked layout and the larger widths sometimes use another, the schedule estimates compare separately optimized static configurations.

## Reproduction from this folder

```sh
c++ -O3 -std=c++20 -ffp-contract=off -framework Accelerate invalid.cc -o invalidfix
./invalidfix
python3 packed.py
c++ -O3 -std=c++20 -ffp-contract=off -framework Accelerate order.cc -o order
VECLIB_MAXIMUM_THREADS=1 ./order
sh cost.sh > native_trial.csv
python3 transpose.py 51973 3 > transpose_trial.csv
python3 tile.py 51973 3 > tile_trial.csv
python3 duel.py > duel_trial.csv
python3 duel_score.py
python3 scheduling.py selected.csv
```

duel_score.py reads the frozen duel.csv and regenerates selected.csv. Use a separate copy to replace it with a trial. All temporary builds use in-memory edits to the shared headers, with output written inside this audit directory. See duel.hh and duel.py. The timing records use only digests, disagreements and time.

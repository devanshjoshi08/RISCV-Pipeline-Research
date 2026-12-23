# Inference cache replication and challenge

## Findings

The two-cyclic-stream phenomenon is reproducible in individual ggml-like dot products. It did not generalize across optimized matrix kernels, superior software blocking or a strong temporal baseline. These are miss and traffic measurements. The emulator provides executed memory accesses, not hardware timing.

- An independent implementation in cache.hh matched all 300 intersecting rows from ../../frontier/ai/rings{,2}.csv. The two samples of 15 traces each used two capacities and five policies. Tracking activation, ownership, renewals, read/write misses and dirty evictions match exactly. These prefixes do not represent 30 independent workloads.
- On pinned ggml AArch64 float32 dots in a 16×16 output schedule with M=16, N=32, K=512 at 32 KiB, LRU gives 17,053 misses, stream16 gives 4,663 and per-set optimal gives 4,095. On half precision with K=1024, the same byte footprint gives identical LRU and optimal counts but zero stream16 savings. Per-load-PC progression alternates zero and one line. Using byte steps instead recovers 4,663. The selector still chooses only by stream length, liveness and age.
- A software-only change to eight output columns gives 3,154 misses under LRU in the K=512 float32 case, with 0.36% more dynamic macro instructions. For K=1024, changing to four columns gives 10,387 misses, ahead of original stream16 at 23,420 and LRU at 34,926, with 0.86% more instructions. No operand repacking or arithmetic changes are needed.
- Five unmodified XNNPACK assembly kernels across 180 configurations showed just 0.6% mean dual activation. Mean miss reduction under stream16 was 0.33% at 32 KiB and 0.57% at 64 KiB, with zero median in both. Only 3/180 and 8/180 exceeded 1%. The respective optimal reductions were 26.97% and 33.08%. Ten single-row vector controls gave no reduction. One-stream activation often helped but regressed the 6×8 subset by 35% and 17% on average.
- In a deliberately stressful alias experiment, discarding the high address bits reduces average ggml LRU misses by 24% / 36% on 40 selected conditions per cache size. The test places operand regions 4 GiB apart on purpose. This demonstrates sensitivity, not the frequency of aliasing in an external trace. Splitting one instruction into 16-byte accesses with unchanged PC eliminates dual activation on these cases. Distinct synthetic beat IDs restore it.

Additional shape checks use 13 different K dimensions, both precisions and two alignments. They are holdouts from the same kernel family, not new application samples. A preselected capacity rule chooses the largest of 16, 8, 4 and 2 output columns such that (columns+1) × row bytes ≤ 7/8 of cache size, using 16 when none fit. Miss reductions below compare with LRU in the original 16-column schedule and average cases equally. The deadline comparator uses unlimited last-reuse histories, an access PC, hit and byte-offset key, an overdue-by-32 expiration bonus and optional load bypass. It is an aggressive control inspired by [Mockingjay](https://www.cs.utexas.edu/~lin/papers/hpca22.pdf), not a reproduction.

| Policy | 32 KiB | 64 KiB |
| --- | ---: | ---: |
| Original stream16 | 12.54% | 13.53% |
| Byte-stride stream16 | 26.24% | 22.51% |
| Deadline control | 25.52% | 21.85% |
| Fixed software tiling with LRU | 41.13% | 31.29% |
| Software tiling and byte-stride stream16 | 43.89% | 32.45% |
| Software tiling and deadline control | 43.77% | 32.30% |

The fixed rule adds 0.32% and 0.12% macro instructions respectively. On the retiled schedule, the byte-aware policy improves on LRU by 4.62% and 2.05%, both with median zero. Relative to the retiled deadline comparator the differences are −0.016% and +0.082%. Under an optimistic 6-wide front end, 8 FP32 multiply-accumulates and 32 B of load data per cycle, the largest LRU aggregate fill and writeback demand divided by ideal cycles was 17.14 B/cycle. The byte-aware policy changes a bandwidth-only roofline by 2.64% / 1.66% at 16 B/cycle and zero at 32 B/cycle. Latency, overlap, prefetch, conflicts, output stores, and congestion require separate study before any performance claim.

## Reproduction

Run in research_20261223/interactions/inference on Apple Silicon with clang 21, Python 3.15 and a C++20 compiler. All third-party code and compiled products stay in ignored local directories. The XNNPACK assembly from [this pinned source](https://chromium.googlesource.com/external/github.com/google/XNNPACK/%2B/a8d4bb35c3107d4e97b7a75574e49f7581ce3033/src/f32-gemm/gen/) is checked against xnnpack.csv. The ggml run uses the [original vector functions](https://github.com/ggml-org/ggml/blob/1b7fc2e968acd728a254926a97e673ce375e0942/src/ggml-cpu/vec.cpp) and [NEON macros](https://github.com/ggml-org/ggml/blob/1b7fc2e968acd728a254926a97e673ce375e0942/src/ggml-cpu/simd-mappings.h) from verified source blobs. A controlled single-core harness follows the [upstream 16×16 chunk schedule](https://github.com/ggml-org/ggml/blob/1b7fc2e968acd728a254926a97e673ce375e0942/src/ggml-cpu/ggml-cpu.c#L1243-L1296). This isolates full-tile loops without framework dispatch, tails or other threads. Both float16 and float32 inputs accumulate in float32 under Armv8-A.

```sh
mkdir -p deps src build .tmp
TMPDIR="$PWD/.tmp" python3 -m pip install --disable-pip-version-check --no-cache-dir --target deps --only-binary=:all: unicorn==2.1.4 pyelftools==0.33
python3 acquire.py
python3 build_kernels.py
python3 build_dot.py
make build/smoke build/replay build/dot_replay
./build/smoke > smoke.csv
python3 check_dpc.py
python3 shapes.py discovery | ./build/replay > xnn_grid.csv
python3 shapes.py vector | ./build/replay > xnn_vector.csv
python3 shapes.py packing | ./build/replay > xnn_packing.csv
python3 dot_shapes.py base | ./build/dot_replay > dot_base.csv
python3 dot_shapes.py tile | ./build/dot_replay > dot_tile.csv
python3 dot_shapes.py alias | ./build/dot_replay > dot_alias.csv
python3 dot_shapes.py base | EXTRA=1 ./build/dot_replay > dot_extra.csv
python3 holdout.py | EXTRA=1 ./build/dot_replay > dot_holdout.csv
python3 audit.py
python3 summarize.py xnn_grid.csv xnn_vector.csv
python3 report.py dot_holdout.csv
```

check_dpc.py additionally uses the peer manifests and prefix cache described in ../../frontier/ai/get_ai.py. Each emulator run checks every numerical result against integer-exact arithmetic and compares aggregate transferred bytes of both inputs and output to expected totals. Input, weight and output memory live in distinct virtual regions above 4 GiB. Event hooks merge adjacent transfers from the same dynamic instruction before line expansion. split=0 includes every touched line, 1 uses only the start, 2 splits into 16-byte beats with common PC, 3 uses a synthetic beat tag, and 4 deliberately truncates the address. In the dot tables mr, nr and nc denote M, N and K block sizes, and order selects float32 (0) or half inputs (1). In XNNPACK tables mr and nr are the microkernel shape, nc the outer output panel, and order=1 loops over panels before row blocks. All kernel caches start empty, use eight ways and 64-byte virtual lines and assume instantaneous fills in program order. The optimal comparison uses per-set next demand with mandatory allocation. It bounds miss counts without bypass and does not optimize dirty evictions.

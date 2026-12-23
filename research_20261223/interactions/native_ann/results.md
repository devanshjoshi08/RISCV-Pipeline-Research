# Native challenge to deferred high-bit distance

[Protocol](protocol.md), [17 shuffled passes](results.txt), [SIFT](sift.csv), [Fashion](fashion.csv) and [verification](run.log). Apple M5 with 128-byte advertised lines, Apple clang 21.0.0. Every arm matched the same 60,693 ordered expansion keys and all 864 final sorted beams. 221,184 scalar comparisons checked the score functions. The direct CPU implementation uses absolute differences and UDOT over uint8 rows or a separate norm and query dot product. All winning arms had software prefetch on. These timings are level-zero only.

| ef=64 | Full median µs | Half µs | Eager µs | Ordered µs | Deferred µs | Eager tail rate | Deferred tail rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| SIFT | 10.481 | 11.097 | 16.782 | 18.999 | 23.223 | 57.22% | 46.43% |
| Fashion | 10.704 | 11.056 | 20.343 | 21.110 | 22.937 | 54.15% | 44.77% |

Geometric paired ratio of direct to deferred time at ef=64 was 0.442× on SIFT and 0.463× on Fashion, with descriptive resampling intervals [0.435,0.448] and [0.456,0.468] respectively. Even the comparison with the best eager split favored eager by 0.711× and 0.876×. The same direction held for ef=16 and 128. Fewer refinements did not translate to reduced latency. These are particular compiled implementations and data sizes, with no claim that packed arithmetic, queue maintenance or memory service alone causes the difference. A hardware accelerator could alter relative costs.

[EDBT 2026 survey](https://www.openproceedings.org/2026/conf/edbt/paper-270.pdf#page=8) provides related evidence about data layouts and vectorization. The stronger transfer and accelerator priors are in [the originating ANN lane](../../memory/ann/RESULTS.md). The saved graph includes its upper-level seeding and independent reference decisions. The timed implementation uses a different split layout, search, scoring, stale-entry policy and heap code. Prefix prefetch uses one hint every 128 bytes, which is not guaranteed to cover all misaligned Fashion bytes. Working sets are small and all runs are warmed.

Reproduce from this directory on a compatible dot-product Arm64 host using `sh reproduce.sh` after the memory lane has populated its input cache via `sh repeat_ann.sh`. The cache files ending in .tmp are disposable. The script verifies source and generated graph digests, and replaces the local output CSVs. To retain results, run on a copied tree. Query order cycles within each repeated benchmark, not across multiple fresh dataset seeds.

# Nine-head GPU transfer result

The [pre-run protocol](NINE.md) and [source hashes](nine_protocol.sha256) cover the [untruncated](nine.csv) and [top 50](nine50.csv) panels. The same scheduled histories yielded identical outputs under each matched AR grouping, including direct ticket selection, and under synchronized versus grouped joint verification. Replay on the warm prompt matched the CPU integer transport and all committed AR2 CDF and cache entries. The FP16 model differs from FP32 by mean per-head TV 0.0054 to 0.0062 on untruncated probes and 0.0093 to 0.0191 on top 50 probes. This includes warm priming rows whose delayed heads do not sample during initialization.

| Support | Policy | Calls | ms per vector | Control time / joint time | 95% interval | Joint wins |
|---|---|---:|---:|---:|---:|---:|
| All | Joint | 25.375 | 2.594 | 1 | — | — |
| All | AR2 grouped 4 | 32 | 2.719 | 1.054 | [0.965,1.150] | 5/8 |
| All | Independent | 28.125 | 2.733 | 1.057 | [0.976,1.145] | 5/8 |
| All | Joint with fresh suffix | 25.625 | 2.602 | 1.006 | [0.925,1.093] | 5/8 |
| Top 50 | Joint | 29.25 | 3.045 | 1 | — | — |
| Top 50 | AR2 | 32 | 2.777 | 0.914 | [0.862,0.969] | 1/8 |
| Top 50 | Independent | 29.25 | 2.905 | 0.954 | [0.911,0.999] | 2/8 |

The first panel shows call savings without a clear latency advantage. The top 50 panel shows a loss. Differences between matching AR schedules are large enough that using a slower grouped AR baseline alone would give misleading evidence. See all [full](nine_means.csv) and [top 50](nine50_means.csv) arms.

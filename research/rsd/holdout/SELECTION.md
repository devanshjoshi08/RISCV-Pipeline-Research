# Frozen workload selection

Recorded 20 December 2026 before compiling or running these kernels. Use the same pinned [Embench-IoT snapshot](https://github.com/embench/embench-iot/tree/09c2ed8c3b7008c95d08b038de4a3f6dc103ed70) as E2. No kernel from E2 is eligible. Use one original input set per kernel and one unpadded layout. Preserve the upstream benchmark bodies, expected data and verifiers.

| Order | Kernel | Reason | Initial repeats | Negative control |
|---:|---|---|---:|---|
| 1 | depthconv | Quantized convolution with regular channel loops | 48 | Change OUTPUT_DATA |
| 2 | ud | Integer LU decomposition and triangular loops | 96 | Change x |
| 3 | tarfind | Archive setup and filename searches | 4 | Change returned a0 |
| 4 | slre | Regular-expression parsing and matching | 8 | Change returned a0 |
| 5 | nsichneu | Generated transition logic with many static branch sites | 64 | Change P3_is_marked |
| 6 | picojpeg | Data-dependent JPEG decode | 1 | Change gMCUBufR |

All six are selected. Try qrduino only if fewer than five can be prepared. No replacement based on RTL results. Prefer 100,000–600,000 instructions from reset. If outside that range, adjust repetitions only from the Unicorn count toward 250,000 and keep at least one complete pass. Retain a longer single pass if necessary. Log every build or verification failure and any repeat changes. Input multiplicity and iteration count are not independent samples. Freeze final image digests before handing the batch to the simulator. This is a workload holdout within Embench on the same processor.

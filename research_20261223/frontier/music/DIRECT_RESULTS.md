# Direct product transfer

[The locked protocol](DIRECT.md) specifies the direct cancellation kernel, comparisons and arithmetic assumptions. Verify source hashes with `shasum -a 256 -c flat_protocol.sha256`, numerical controls with `python3 -B direct.py` and `sh metal.sh direct_gpu.py`, and panels with `sh flatbench.sh`. These scripts rebuild the output CSV files. All original verifier and AR trajectories reproduced the prior aggregate counters. [Every arm](flat_means.csv) uses one Apple M5 and the same eight initial histories per model, without independent held-out sampling. A ratio above one favors the direct verifier. The AR2 column uses the faster matching schedule by mean duration.

| Model | Support | Direct calls | ms per output | AR2/direct | Independent/direct | Binary/direct |
|---|---|---:|---:|---:|---:|---:|
| MusicGen | All | 23.875 | 4.777 | 1.222 | 1.108 | 0.998 |
| MusicGen | Top 50 | 27.375 | 5.742 | 1.063 | 1.020 | 1.005 |
| Parler | All | 24.500 | 2.563 | 1.144 | 1.144 | 1.057 |
| Parler | Top 50 | 29.375 | 3.153 | 0.922 | 0.995 | 1.051 |

Every binary/direct duration interval includes one. The joint verifier's untruncated gain over independent had exploratory intervals [0.999,1.228] on MusicGen and [1.016,1.288] on Parler. The Parler top-50 direct path had about the same mean time per model call as independent verification and 5.5% less time by control/direct ratio than binary verification. This failed to overcome the near-absence of call savings. The [support bound](SUPPORT.md) explains conditions behind this negative transfer. These controls suggest a future design should address model calls or change the proposal law. Further optimization of integer arithmetic alone appears unlikely to deliver a large cross-model speedup.

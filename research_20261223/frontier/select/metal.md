# Native GPU follow-up

**Main limitation.** Once a practitioner adjusts the tree budget before target verification, the best measured GPU-only time per emitted token with dense projection is within 4.1% of the best with candidate screening on all eight model / shape / batch cases. Variation in CPU wait and dispatch is larger. Fixed broad trees overstate viable gains. Drafting cost, throughput across successive decoding rounds and model serving remain unmeasured.

## Procedure

Use Apple M5 and the same local inputs as [tree.md](tree.md). `device.mm` tests a runtime compiler and dispatch. A standalone metal command-line utility was unnecessary. Kernel templates follow [Apple's MPP guide](https://developer.apple.com/download/files/Metal-Performance-Primitives-Programming-Guide.pdf). `wall` is steady-clock host microseconds through command completion, including Metal command encoding and traversal of actual selected tokens. `gpu` sums [command buffer GPU times](https://developer.apple.com/documentation/metal/mtlcommandbuffer/gpustarttime) and excludes between-launch CPU work. Timings on this shared host vary substantially. They are exploratory measurements. Run from select/ with existing trees and models, in a copy for preserving existing CSV files.

```sh
sh lazy.sh 2
python3 lazyview.py
sh gpu.sh 3
python3 gpuview.py
sh mpp.sh 2
python3 mppview.py
sh shapes.sh
python3 shapesview.py
python3 draftscore.py
shasum -a 256 -c draftscore.sha256
sh budget.sh 2
python3 budgetview.py
```

- `lazy` is the CPU control. Mode 8 projects a first chain and uses the actual selection to determine if a later chain is necessary, preserving prefix KV. Mode 9 projects just offered and context token scores from newly computed chains and speculatively appends unseen viable alternates. It defers full projection until all protected paths are computed. Final head time drops, but unnecessary body passes increase, e.g. Qwen binary B4 1.50→2.25 waves. Mode 9 loses seven of eight cases despite matching all emitted tokens.
- `gpu` compares FP32 [MPS matrix multiplication](https://developer.apple.com/documentation/metalperformanceshaders/mpsmatrixmultiplication) with full target rows (0), guarded pooling (1), unguarded pooling (2) and ordinary first-chain replay (3). The guarded route uses the CPU-style envelope and full dense fallback for close winners or slot overflow. One recurring request per model caused fallback, 25% of B4 batches. Guarded speeds 1.21–2.53× dense, but the more efficient BF16 comparator below largely removes the advantage.
- `mpp` uses native Metal 4 BF16 input tensors with FP32 destination at fixed tiles 16×32, 32×64 and 64×64. Inputs are the original BF16 weight and postnorm bit patterns. The matrix loop and inner dimension are identical for all projections within a tile configuration. Full and candidate cells use the same shader with different addresses and output strides. Context screening gathers a candidate ID list, projects against each target state using this shader, follows the winning child if any and projects fixed maximum-depth+1 slots. GPU reduction resolves exact score ties by lower token ID. A batch-wide candidate projection computes cross-request cells, but each request consumes only its own columns. All 1,253,376 checked candidate cells and 174,276,864 selected logits matched corresponding dense scores exactly on this hardware. This empirical equality depends on identical tile arithmetic and finite inputs. A port must recheck the numerical contract. Best wall ratio across tiles for each arm, Smol beam 0.986/1.549 B1/B4 and binary 1.114/2.738. Qwen 1.047/1.107 and 1.115/2.323.
- `target` includes a complete GPU target verifier. Each arm runs BF16 linear layers and FP32 residuals, attention and KV. Real prefixes are prefilled once before timing. The online attention recurrence visits precisely the selected ancestors. Every retry in mode 2 waits for the previous GPU pass, follows actual selected children and preserves their prefix KV. Mode 0 projects every query, 1 uses candidate screening. All arms share tile configuration. Retained states are bitwise checked against dense for each state. Relative postnorm RMS differences from the separate CPU FP32 reference are 0.33–1.29%. All retained GPU states and emitted paths agree across same-shape settings. Best dense/screened wall ratio over three tiles, Smol beam 0.990/1.068 B1/B4, binary 0.984/1.078. Qwen beam 1.023/1.159, binary 1.065/1.169. Stopping on the first alternate child can be cheaper per token and changes subsequent rounds.
- `budget` extracts exact original cumulative draft log probabilities. Regeneration checks that all four tree archives match byte for byte. Before verification keep the highest 4, 8, 16, 31 or 63 cumulative probability nodes, preserving ancestors and original relative order. Check each emitted path is a prefix of the original tree's path. Two rounds, alternated order, shuffled configurations, one target pass per arm. Tune tile and tree size independently on this workload as an optimistic diagnostic. Best dense/screened wall ratios Smol beam 1.017/1.110, binary 0.992/0.960. Qwen beam 1.039/0.976, binary 1.132/1.062. Corresponding best GPU-time ratios Smol 1.005/1.041/1.008/1.020, Qwen 0.998/1.020/1.015/0.998. The discrepancy cautions against interpreting wall fluctuations as a mechanism effect.

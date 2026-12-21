# What is the value of preventing these collisions?

[Initial plan](PLAN.md) · [Failed wiring and two corrections](REWIRE.md) · [Independent proof](../referee/readout.md) · [All arms](results.csv) · [Core sensitivity](CORE.md)

The objective is deliberately narrow. For a fixed PC consider a warmed stream made of aligned periodic episodes with one inverted terminal direction at n=30…157. A linear 14-bit history fold can distinguish the exit from earlier unflipped continuations at the same phase exactly when the seven age columns have rank seven and no early deviation projects into their span. The usual compact predictor fold violates the second condition. A seven-way parity correction fixes it but increases errors elsewhere. The first proposed five-wire remedy missed a collision with position 14 at n=93. Both revised maps pass all 372,764 same-phase comparisons checked by the [independent enumerator](../referee/native.txt). Even the repairs lose that guarantee for other detectors or unaligned episodes. They do not eliminate table capacity, row sharing or cross-phase interference.

## Sensitivity at zero update delay

Entries give **P12 errors** with a shared new mapping. Compare both against original P12 and against raw under the same mapping in [results.csv](results.csv). Columns have different sample sizes. The x86 column counts 57 regions of 16 programs.

| Fold | Synthetic sweep | RV32 development | RV32 new | x86 regions |
|---|---:|---:|---:|---:|
| Original | 1,193,984 | 46,530 | 53,747 | 712,814 |
| Add parity | 1,438,208 | 47,686 | 53,394 | 718,965 |
| First five rewires, failed proof | 586,752 | 48,682 | 52,034 | 707,499 |
| Six rewires | 587,776 | 48,953 | 52,080 | 711,807 |
| Five changes and one extra XOR | 587,264 | 48,613 | 52,887 | 708,236 |

The failed map can have fewer misses than either proven repair. Six rewires save 606,208 synthetic P12 misses, while the same wiring saves **662,016** raw misses. The incremental encoding gain thus shrinks on that sweep. It would be incorrect to credit the combined result to the proof. Match the baseline hash. The [occurrence analysis](../natural/summary.csv) limits practical claims further. These wiring variants are outside the mapped timing comparison. No search for a favorable hash was performed after the two corrections.

# Decoder results after stronger controls

[Locked comparator](FUSED.md). [Exact count checks](tilecheck.txt) bound observed token-law TV at 5.82×10⁻⁶ vs FP64 over 64 initial rows. The integer confidence differed from FP64 by up to five units of 2⁻²⁴. Every width multiple tested there agreed on its shared logits and marks. All 18 timed tapes matched on position, token, confidence and final output.

| T | Dense mean ms | R16 speed | R32 speed |
|---|---:|---:|---:|
| 64 | 263 | 0.968 | 0.980 |
| 128 | 810 | 1.024 | 1.013 |
| 256 | 2204 | 1.037 | 1.080 |

[Paired data](fused.csv), [summary](fused.txt). Ratio uses the geometric mean over six scenes. A single [T512 scout](scout.csv) using seed 558714 increased from 1.037× at R16 to 1.100× at R32. Its output had only 8.1% distinct four-grams. Run `sh perm/fused.sh 1 558714 tile 512 > perm/scout.csv` from the interactions folder. Absolute wall times were sometimes worse than the earlier log-sum-exp run. Different seeds, compiler paths, sessions and device clocks confound comparisons across runs.

[Independent audit](../../audit/tlc/RESULTS.md) used a stronger packed dense evaluator. It maintains active positions by swapping a removed slot with the last one and avoids host readback until all events complete. On four fresh T=256 contexts, R32 scored 1.160× against our sorted synchronous baseline but only 1.019× against the fastest measured dense for each text. At T=128 both R16 and R32 lost, as did R32 at T=512 in one exploratory case. No robust speed claim survives. Projected row savings are substantial, but rows have little marginal cost in narrow matrix regimes and every failed certificate costs another host synchronization.

The independent check also verifies all finite token draws on 1,280 positions and finds no clock inequality violations in a stress test. A production guard would require a common tie policy and either an explicit common rounding floor on adjusted clocks or a verified bound for the target hardware. The real-valued proof alone does not imply those implementation properties.

[Who Gets Unmasked](https://arxiv.org/pdf/2610.24795#page=13) already uses Gumbel top-k for the sampled-mark rule. [Filtered Gumbel Sampling](https://arxiv.org/pdf/2612.26706) uses a conservative numerical filter to save arithmetic over logits. [The Round Complexity of Exact Sampling with Interval Weights](https://arxiv.org/pdf/2612.22215) studies item access, round limits and cached rejection in a more general opaque model. Projection skipping in TLC is an application of known bounding principles. A different optimization target is [the chance of finishing within a fixed budget](law/ANCHOR.md).

# Numerical contract

Both timing scripts target an operational finite version of confidence sampling. Neither script is an argument for bit-exact sampling of a real-valued law. Float ticket mapping, 24-bit integer confidence, approximate softmax, float matrix products and finite exponential clocks are part of the tested interface. The first certificate uses strict inequality to ensure that a tied candidate outside the inspected prefix triggers a full scan. Unmasked slots are sent to the end by a large constant. Inactive dummy rows never win at the observed input ranges. Each score path uses the same MLX compiled step for all arms and the same FP16 projection weights. A different matrix shape can change per-row arithmetic on a different library, accelerator or input, so numerical agreement is a measured property of this panel. A shape-invariant production implementation could split the dense projection into common 16-row tiles, at the cost measured in [head timings](BENCH.md).

The guard test runs the original source after verifying its hash and making a checked in-memory substitution of method list, width/depth policy and warmed widths. No source modification to the frozen primary run is needed.

## Measurements

[Guard summary](guard.txt) uses six new tapes at the same contexts. Dense mean times for 48 and 96 reveals were 217.4 and 571.6 ms. The 16-row guard (one-step check) averaged 222.5 and 516.3 ms. Ratios 0.978× and 1.107×, faster on 1/6 and 6/6 respectively, with a 95% passage-resampling interval 1.096–1.118 for the latter. The 32-row guard gave 1.001× and 1.066×. Raw [tapes and timing](guard.csv), [fidelity checks](fidelity.txt).

Two exploratory longer cases at 256 total positions, 192 reveals. Dense and guard16 [elapsed time ratios](long.csv) of 1.14× and 1.50×. Guard32 gave 1.19× and 1.32×. Same integer confidence and token/position tape per pair. Small panel under time pressure, no generalization claim.

```sh
cd perm
MLX_ENABLE_TF32=0 sh ../../order/python.sh long.py 2 725118 lse > long.csv
python3 full_score.py long.csv > long.txt
python3 fidelity.py long.csv
```

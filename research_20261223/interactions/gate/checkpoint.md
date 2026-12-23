# Certified stopping inside gated feed-forward layers

Reuse the [controlled local model states](../../frontier/select/findings.md) with all the same short prompts and tokenization assumptions. Related work covers [learned gates](https://arxiv.org/abs/2611.11223), [approximate salience](https://arxiv.org/abs/2607.27591), and [bit-serial early termination](https://cseweb.ucsd.edu/~hadi/doc/paper/2022-isca-leopard.pdf). This asks how much exact dynamic quantization could avoid *before* computing a full up-projection weight row.

```sh
shasum -a256 -c gate/sources.sha256
python3 gate/launch.py probe
python3 gate/report.py gate/probe_*.csv
python3 gate/launch.py planes
python3 gate/planes.py
python3 gate/launch.py refine
python3 gate/refine.py
```

The script inserts taps into private copies of the dense forward implementations and runs one Accelerate thread at a time. Every final hidden vector must exactly reproduce the earlier dense reference. Quantization is a local counterfactual within each layer. It does not replace the full model or establish model quality. An ordinary post-quantization zero skip could avoid some downstream work already. The measured quantity here is *additional up-projection weight bits only*.

[Initial probe](probe.hh) uses BF16 weights expanded to FP32 and a Cauchy norm bound with 0.02% widening for the up dot. Check every bound against actual results. Score the zero condition under a symmetric activation scale set by the largest product magnitude in a group. Even knowing that maximum perfectly, only 1.627% and 0.807% of channels skip in Smol and Qwen at 4-bit outputs with group 128, despite 56.05% and 51.19% zeros, respectively.

[Single-cut pilot](planes.hh) uses INT8 input per token and INT8 up weights per row, retaining dense floating gates. Signed integer dots have at most 896 products of magnitude ≤127² and fit 24 significant bits. Compute a high-part dot. The doubled missing product centered on the unsigned low-bit midpoint has absolute error bounded by the lower of its L1 and Cauchy controls. Resolve all potential maxima first. Omit the remaining low bits if both interval endpoints yield the same code at the resulting exact maximum scale. Check every omission. Best 128-channel 4-bit output savings are 7.70% and 5.56% before layout costs. With 8-bit outputs these fall to 0.73% and 0.34%.

[Progressive pilot](refine.hh) uses no weight-bound metadata. Begin with half of each integer weight, using the signed arithmetic right shift. With s bits remaining, the missing integer dot lies between (2^s − 1) times the sum of negative input codes and the same factor times the sum of positive input codes. Map the endpoints through the same FP32 dequantization and known gate. Compute a range for the group maximum magnitude by maximizing lower and upper magnitudes over unresolved rows. A row can stop only if its upper magnitude is less than the proven lower maximum and all combinations of extremal allowed scale and value map monotonically to one code. It cannot then affect any later maximum. Refine one bit at a time, asserting every dense code match. Oracle removes uncertainty about the group maximum. Traffic packs each low bit plane by row with 64-byte reads, counting touched lines once. B4 uses the union of four adjacent positions inside a prompt, dropping incomplete groups.

| Model | Up weight / output bits | Perfect scale % | Progressive % | B1 line % | B4 line % |
|---|---:|---:|---:|---:|---:|
| Smol | 8 / 4 | 14.764 | 9.118 | 5.542 | 0.995 |
| Qwen | 8 / 4 | 10.078 | 5.443 | 4.111 | 0.541 |
| Smol | 8 / 8 | 1.259 | 0.792 | 0.290 | 0.006 |
| Qwen | 8 / 8 | 0.573 | 0.312 | 0.190 | 0.001 |
| Smol | 4 / 4 | 3.262 | 0.240 | 0.144 | 0.001 |
| Qwen | 4 / 4 | 1.554 | 0.074 | 0.050 | 0.000 |

These percentages exclude gate, down, norms, scales, attention, synchronization and repeated reduction costs. The informative settings with matching projection and output widths show very little traffic benefit. Decline escalation.

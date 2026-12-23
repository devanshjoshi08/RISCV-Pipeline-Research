# Repeated text as a source of exactly reusable work

Run here after preparing the pinned public models in [select](../select/findings.md). Execute `python3 replay.py`, `python3 summary.py`, `python3 quantized.py`, `python3 costview.py`, `python3 pairing.py`, `python3 pairview.py`, `sh narrow.sh`, `python3 narrowview.py`, `python3 fused.py`, and `python3 fusedview.py`. No generated binary is tracked. Rebuilding requires Apple Accelerate and the last four probes require Metal 4 tensor operations. CSVs and sources are frozen in checksums.sha256. Treat all results as local pilot evidence.

## Controlled alignment

The two models use a 32-token prefix followed by the same 192-token suffix drawn from the synthetic ASCII contexts. Controls leave the prefix unchanged, change its first non-BOS or final token, swap all 31 tokens, insert eight, repeat the suffix, or replace the suffix. BF16 rounding is applied at the four linear input boundaries, QKV after rotation and before the attention reduction. FP32 residual streams and the original C++ path are retained.

One early-token edit yields zero exactly matching cached key or value vectors after layer 0 in both models, even at a grouping of 32 consecutive channels. Full-vector linear input reuse weighted by MACs is 0.521% on SmolLM2 and 0.288% on Qwen and comes from the initial token embeddings. Identical-prefix controls agree. High cosine similarity is insufficient to infer exact reuse. Grouping post-hoc activations into hypothetical 4-bit codes seemed more favorable but changes the model when executed.

## Integer control

The W8A8 replay uses a symmetric activation scale per token and weight scale per row, quantized to BF16. Integer products are exact in FP32 tiles of inner dimension ≤1024, as 1024×127² < 2²⁴, then summed in INT32. Against the earlier BF16 control on the sole reference suffix, W8A8 matches 186/192 and 171/192 top tokens, with next-token mean NLL 2.198 → 2.198 and 2.159 → 2.191 on 191 teacher-forced positions. Uncalibrated W4A4 matches 2 and 13 and exceeds NLL 9.5 on both. W8A4 also fails. These checks do not establish production quality.

Given co-scheduled A and B, an activation-difference projection permits exact reconstruction of unscaled integer sums, W·B = W·A + W·(B−A). Each can then use its own activation scale. On an early edit, a per-operation oracle choosing direct versus difference for B saves 18.1% / 17.0% of pairwise nonzero work. Quad-group gating cuts this to 4.3% / 4.2%. On a swapped prefix the figures are 11.9% / 10.3% and 2.3% / 2.2%. Storage of historical unscaled sums and scheduling costs are omitted.

Across 24 sampled pairs per layer, 16-lane signed-width groups rounded to nibbles give 22.5% / 22.7% ideal savings on the early edit, 18.2% / 16.7% on the swapped prefix, and losses on unrelated suffixes. More elaborate invertible small-integer recodings add less than one percentage point. Related work includes [Diffy](https://ieeexplore.ieee.org/document/8574537/), [DeltaCNN](https://openaccess.thecvf.com/content/CVPR2022/html/Parger_DeltaCNN_End-to-End_CNN_Inference_of_Sparse_Frame_Differences_in_Videos_CVPR_2022_paper.html) and [RAC](https://arxiv.org/abs/2608.04991). The basic differential idea has direct precedent.

## Hardware falsifier

The M5 Metal tensor tests compare matching products with signed 8- or packed 4-bit activation storage. The stricter fused control runs a single dense INT8 operation with twice as many rows against two operations with identical weights and n rows each, one INT8 and the other INT4. All differences are optimistically assumed to fit four bits and packing plus recovery are free. Four repeats per command, eight measured rounds, rotating order, best median among 32/64 tiles independently. Exact INT32 results are checked. The mixed path is slower in 15/18 shapes with best gain 2.3%. This measures only isolated projections. Hardware timing and overlap with differential execution demote the proposed mechanism.

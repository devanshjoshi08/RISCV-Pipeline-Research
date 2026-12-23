# Exact output selection checkpoints

## Data and reproduction

These are controlled workloads on real weights, evaluated on Apple M5 32 GB, macOS 26.5.1 arm64, clang 21 and Python 3.15.3. Use the commands in a separate copy if preserving the original CSV timings. No external Python packages. `inputs.py` and `qbuild.py` check upstream SHA-256s and pinned revisions [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M/tree/93efa2f097d58c2a74874c7e644dbc9b0cee75a2) and [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775). Qwen weights are cached at `../../scratch/traces/frontier_select/qwen.safetensors`. Synthetic ASCII prompts and explicit BOS are in `inputs.py`. The minimal ByteLevel tokenizer handles this corpus. Our CPU implementation uses [Llama](https://github.com/huggingface/transformers/blob/v4.40.1/src/transformers/models/llama/modeling_llama.py) and [Qwen](https://github.com/huggingface/transformers/blob/v4.45.2/src/transformers/models/qwen2/modeling_qwen2.py) architectural specifications with tied BF16 weights, FP32 expansion, FP32 attention and untuned scalar softmax. No equivalence claim with production model runtimes.

```sh
export VECLIB_MAXIMUM_THREADS=1
python3 inputs.py > contexts.txt
python3 qbuild.py
cp prefix.cc cache/qbuild/prefix.cc
for op in forward batch prefix
do
  c++ -std=c++20 -O3 -ffp-contract=off "$op.cc" -framework Accelerate -o "$op"
  "./$op" > "$op.csv"
  c++ -std=c++20 -O3 -ffp-contract=off "cache/qbuild/$op.cc" -framework Accelerate -o "q$op"
  "./q$op" > "q$op.csv"
done
shasum -a 256 -c pilot.sha256
python3 report.py batch.csv qbatch.csv
python3 prefix.py prefix.csv qprefix.csv
```

## Quantized output screen

`screen.cc` and `outlier.cc` are exploratory probes with a fixed empirical tolerance. Use `batch.cc` and `cert.hh` for the stronger controlled test. For opposite prompt-parity calibration, choose 16 channels by sum of postnorm activation squares. Hold these channels exact. For groups of 64 cold dimensions, BF16 scale = max absolute weight / 255 rounded to BF16. Encode the nearest representable odd multiple between ±255. For code q in [0,255], the high nibble contributes (32 floor(q/16) − 240) times scale. The low nibble contributes (2(q mod 16) − 15) times scale. Preserve FP32 dequantization. The output uncertainty is the L2 norm of the row residual times the cold activation norm, plus a conservative γ(D+4) FP32 reduction margin scaled by full activation and sum of relevant weight norms. Upper norms are rounded upward in FP16. Assumptions include finite ordinary-range FP32 arithmetic, exact BF16 inputs rounded to nearest even, no reduced precision accumulator and no intermediate dequant rounding. The independent audit found explicit failures if dequant is rounded to BF16. The initial winner of the coarse projection is rescored using the reference arithmetic. Only rows whose upper bound can beat that incumbent progress, first to residual nibbles then BF16. Greedy and full-vocabulary Gumbel at unit temperature both use the same token-dependent noise before and after screening. Later rescoring here indexes a dense reference, so these are work and byte estimates.

- Greedy singleton estimated weight bits read per parameter, Smol then Qwen. Staged 4.736 / 4.525, ordinary INT8 8.085 / 8.054, direct outlier-aware INT4 4.961 / 4.533. Grouping 16 vocabulary rows makes staged more competitive than direct INT4, though fitted scales and other controls narrow the difference. The independent channel-rescaled direct control reached 4.406 on Qwen. Counts reproduced independently in `../../audit/out_match.csv`.
- B4/16 use adjacent positions, small shared prompts, and ideal union of requests. Intermediate traffic, duplicated storage, row access granularity beyond the specified grouping and hardware timing remain uncharged. [Exact sampling with interval weights](https://arxiv.org/abs/2612.22215) §5 overlaps the incumbent method, and [residual norm pruning](https://www.mdpi.com/2078-2489/17/11/1054) covers closely related retrieval. No broad lead.
- `prefix.cc` uses known teacher-forced next tokens as speculative proposals. A higher-scoring witness makes later queries unnecessary, while the rejecting token still requires final selection. Policy 4 delays refinement by four tiles with two 128-row tiles of witness latency. At 16 positions it keeps 15.5% / 18.1% of coarse MACs, vs 15.3% / 18.0% for policy 0 with ordinary BF16 witnesses. These proposals are weak and sequential. The paired tree experiment in [tree.md](tree.md) supersedes this probe.

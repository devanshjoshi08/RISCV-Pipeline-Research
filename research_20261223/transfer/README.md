# Cross-model check on conditional speech code distributions

[Parler TTS Tiny v1](https://huggingface.co/parler-tts/parler-tts-tiny-v1/tree/fe1bd939bb05464d39a76e20cf8a35d4e6885571), pinned official safetensors. The [reference implementation](https://github.com/huggingface/parler-tts/blob/d108732cd57788ec86bc857d99a6cabd66663d68/parler_tts/modeling_parler_tts.py#L214-L275) specifies the delay mask. We evaluate a fixed number of autoregressive code vectors, sampling only classes 0…1023 after BOS, suppressing EOS and the unused classes. No waveform or codec decoding. This does not measure a complete text-to-speech request. Weight storage, embeddings, T5 encoding, per-layer cross-attention states and per-text prompt prefill must be charged in any timing claim. The current experiment counts passes after conditioning, excluding verification by teacher forcing.

## Reproduction

Apple Silicon, Accelerate, Python 3.12 plus uv. From the research root, in a fresh copy if preserving archived outputs.

```sh
python3 -B transfer/fetch.py
sh transfer/python.sh transfer/inputs.py
sh transfer/build.sh prefix
( cd scratch/parler && export VECLIB_MAXIMUM_THREADS=1 && ./prefix 24 88 50 && ./prefix 24 88 0 )
sh transfer/hold.sh
```

The [inputs](inputs.py) contain 24 short locally written sentences and six reused style descriptions, in fixed order. Conditional T5 outputs come from the saved weights. Dense causal C++ decoder math in [model.hh](model.hh) uses the pretrained positional table and 14 full transformer blocks with cross-attention, nine heads, and a ragged prompt mask. Its pre-generated autoregressive BOS staircase and subsequent 88-position paths seed shorter runs. All normal speculative wave launches, including warm prefill, are compared by a 64-bit hash of every FP32 logit against a fresh model-cache evaluation of the final histories. The same [lane policy](../sweeps/lane.hh) as in MusicGen is reused with nine leaves. The implied tree groups 7 and 8 with 0, then 1 and 2, then the group 3 through 6. An [independent dense check](../audit/parler/RESULTS.md) reconstructed T5 and decoder equations. It supplies independent floating-point agreement checks and a counterexample to assuming equivalent EOS behavior.

## Pilot

First eight prompts, 16 warmup rows and 32 generated rows. [Width four full](w4k0.a.txt) and [top 50](w4k50.a.txt) take 24.50 and 28.00 calls with the backward rule, compared to 24.875 and 29.625 for joint correction with head-wise refresh, 27.125 and 28.75 for verifying each head separately, and 29.375 and 31.625 for ordinary joint correction with shared Gumbel refresh. The difference from the stronger controls is small and noisy. Width two [full](w2k0.a.txt) and [top 50](w2k50.a.txt) controls leave little room for hardware overhead. New trajectory seeds, continued samples of the same prompts or wider windows would not constitute independent model families.

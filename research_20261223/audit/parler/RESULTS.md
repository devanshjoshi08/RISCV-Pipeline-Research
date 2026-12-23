# Parler Tiny decoder audit

Input is the team's pinned [Tiny v1 checkpoint](https://huggingface.co/parler-tts/parler-tts-tiny-v1/tree/fe1bd939bb05464d39a76e20cf8a35d4e6885571), numeric conditioning arrays and discrete prefix references. No audio or rendering. Only local installed numerical libraries and safetensors data were loaded. The downloaded modeling source was inspected, never imported or run.

check.py reconstructs the eight-layer T5 text encoder in PyTorch from embeddings, bidirectional relative-position buckets, RMS normalization, attention and gated feedforward weights. It tokenizes the team's locally authored texts again and rebuilds the projection to the decoder width. All 24 style and prompt tensors agree exactly. The independent decoder uses dense triangular self-attention, full cross-attention to the unpadded T5 states, causal prepended prompt embeddings, positional weights, all 14 transformer layers and all nine output heads. See the [public decoder source](https://github.com/huggingface/parler-tts/blob/main/parler_tts/modeling_parler_tts.py) and local hashes for the inspected version.

The first four histories in each of the two reference archives exercised 6,488,064 retained logits across 88 steps. Against the tested C++ reference, largest absolute deviation was 0.000187 and largest per-head full code support TV was 0.00001413. No top-one discrepancies. Replacing every input in the second half with a different ID changed later scores and left all earlier scores bitwise equal. A one-position offset sensitivity check gave mean absolute deviation about 0.37.

* Across 24 histories, all 19,008 input tokens per archive obey BOS at t≤head and only codes 0 through 1023 afterward. The 17,928 sampled active inputs on the top-50 path all lie in the prior allowed set. That path has zero boundary ties and the eight-head MusicGen setup is not assumed here.
* At valid output positions t≥head in the first four top-50 cases, dense PyTorch and C++ agreed on every truncated support. One *hypothetical* 50th-place discrepancy appears on the untruncated path, with TV 0.00908 after imposing this unused truncation.
* The C++ workload intentionally suppresses all 64 scores above the 1024 code alphabet. The [standard EOS processor](https://github.com/huggingface/parler-tts/blob/main/parler_tts/logits_processors.py) can allow the first unfinished codebook to terminate. Head zero's observed EOS probability reached 0.001225 on the sampled top-50 panel and 0.01746 on the untruncated panel. EOS would enter two top-50 active outputs on the former path. Scores on forced delayed positions can assign nearly unit mass to EOS but the delays override such samples. Report the target as fixed-duration, restricted-code continuation. There is no test here of variable duration generation, quality or speed.

To reproduce with the existing offline environment, run the following in this folder.

```sh
sh run.sh reference-50.bin reference-0.bin
UV_OFFLINE=1 sh ../../transfer/python.sh scope.py
UV_OFFLINE=1 sh ../../transfer/python.sh archive.py
```

scope.py imports the numerical implementation from check.py. archive.py validates active support and the one-row shift directly from both archives. The scripts retain only numerical summaries.

# Output-projection gate

Run `sh run_select.sh` from audit/ against the archived caches. See `select_protocol.sha256`, `select_challenge.sha256`, `out_match.csv`, `out_summary.csv`, `out_decode.csv`, and `out_numeric_{smol,qwen}.csv`. No original simulation source was linked. Independent code reads the BF16 embedding byte ranges directly, with the precomputed FP32 prompt states as a shared dependency. No independent validation of upstream model or tokenizer fidelity. No host timings inferred from byte totals.

## Replication

Across SmolLM2 and Qwen, 9,760 B1 rows match the archived single-query counts exactly (610 positions × four common layouts × two decisions × two retrieval granularities). Gumbel uses the same deterministic perturbation per row throughout. For the two cascade layouts the independent scalar FP32 exact rescores all matched dense FP32 SGEMM, including every selected winner. This does not guarantee arbitrary dot kernels use identical arithmetic. The largest prompt residual-to-bound ratios on the 16-hot cascade were 0.234/0.207 Smol and 0.187/0.178 Qwen at the two precision levels.

Power and hot-channel calibration uses whole opposite-parity prompts, excluding BOS positions. Observed no direct same-prompt leakage. This evaluates two static deployed layouts per model. The tests contain only eight synthetic prompts, not an unseen domain. Hidden norms are runtime metadata. All grouped weight scales, residual norms, upper margin, selected hot identities and channel powers are precomputed offline. Reusing a layout across a different model or adapting outliers/scales at run time would require new matching metadata.

## Costs and controls

Greedy B1 mean streamed bits per weight, including sparse 128-byte line unions and hot metadata, assuming separate densely packed planes, no cache overlap, no temporal reuse, one-row retrieval, and on-chip score retention.

| Scheme | Smol | Qwen |
| --- | ---: | ---: |
| Staged 16 hot | 4.7554 | 4.5253 |
| Direct INT4, 16 hot, per-group max | 4.9606 | 4.5334 |
| Direct INT4, 16 hot, offline SSE fit | 4.9127 | 4.5247 |
| Direct INT4, no hot, fitted channel powers | 17.3386 | 4.4055 |
| Direct INT4, 8 hot, fitted channel powers | 5.5885 | 4.4207 |
| Staged 8 hot, channel powers | 4.8569 | 4.4195 |

Channel powers are per-column powers of two from the fourth root of training energy relative to median. Fitted scales use two seeds and up to two least-squares updates per seed. The non-staged Qwen challenger can match or undercut mean bytes in B1 while fetching far more exact rows. Tail latency and larger batch costs may favor the cascade. Smol-style activation outliers defeat the no-hot control. No shared winner. Each 16-hot staged layout keeps 24.67/24.52 bits per weight including tied BF16, versus 20.64/20.50 for fitted direct. Scores alone need 192 KiB or 593.5 KiB per token in FP32. Spilling them once adds 0.1111/0.0714 bits per weight per token, excluding additional mask and norm accesses. Neither read model includes row request overhead, repacking traffic, dynamic working-set contention, or additive per-stage latency.

B4 from four independent held-out sequences at equal position increases Smol 16-hot tile-16 mean from 6.3800 to 6.8077 ideal bits/weight compared with batching adjacent tokens over exactly the same token subset. Qwen changes from 4.7988 to 4.8496. Adjacent-token batching is relevant for prefill or speculative verification, with no automatic equivalence to decode batching. Quantities are per matrix scan. See out_decode.csv for the balanced intersection and out_summary.csv for all feasible positions.

## Precision gate

With static BF16 scales, multiplying by signed small integers is exact in normal FP32. The accumulation margin uses γ(D+4) multiplied by the sum of row norms and the upward rounded hidden norm, plus the cold residual Cauchy term. This assumes finite normal products, no intermediate truncation to TF32/BF16, and outward evaluation of metadata and comparison. The pilot bound survives every constructed hidden vector aligned to the row error. A BF16 tensor implementation rounding both reconstructed coarse and delta weights first breaks that bound on 44,793/49,152 Smol and 145,938/151,936 Qwen aligned-direction probes in fold 0. For instance, Smol row 3921 at fold 0 has gap 0.02127133 versus 0.01967596 allowed. This is an adversarial mathematical counterexample to using metadata from different arithmetic. It is not a natural prompt failure, nor evidence of an invalid FP32 pilot. Computing row norms and the margin from the rounded values restores the bound in all aligned-direction probes. Modes 0,1,2,3 are FP32, BF16 coarse only, both components BF16, or combined reconstruction rounded to BF16. Fused mode has no first-stage probe.

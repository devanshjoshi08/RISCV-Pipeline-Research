# Frozen prediction experiments at 09:01 UTC

> **Superseded for performance interpretation.** The DPC4 Berti prefetcher in these runs can evaluate shifts outside the 64-bit range. Preserve these exact executable observations for diagnosis only. Use the [bounded replay](../valid/README.md) for comparisons involving data prefetch. No-prefetch and independent input checks are unaffected.

In the integrated timing model Tango saved 309 branch mistakes under the native generator but ran 10,971 cycles longer. Whiskey moved the other way. Compare their exact recorded direction stream, and Merced as a case with agreeing signs, to interventions with beneficial and harmful changes isolated. Outcomes are from the correct-path trace. No retraining. Keep BTB targets that are missing or faulty. Changes are applied to the **issued** predictor answer (including always-taken BTB overrides). Validate replay against exact timing and prefetch event digests. An ordinary predictor error improvement can still contain both helpful and harmful changes, so test a perfect one-sided improvement separately.

For the clean four-way contrast, require identical predictions through the first 505k instructions including warmup. Change only conditional directions in [505k, 1500k). Match overdraw to original A when possible. Replay at fixed branch order under prefetch-on and no prefetch. Flag edge effects at interval end. A large interaction under prefetch-on may come from prefetcher learning, memory timing, queue saturation, or chance. Distinguish these before proposing a mechanism. Cases post-selected for interesting signs. No representativeness claim.

## Tango boundary · 09:03 UTC

On Tango the hybrid treatment changing 1,362 decisions after 505k saves 8,205 cycles. The complete challenger instead adds 10,971. First identify whether this discrepancy is due to 455 decisions before 500k or just five near the phase boundary. For exact paired accounting replay the challenger direction stream with the baseline prefix through each of those five discrepancies in order. Each adjacent pair then differs at only one conditional direction. Run with and without data prefetch. This post hoc sequence finds examples of sensitivity, with no claim about their frequency or whether the changes are helpful on average.

## Diagnostic replay

From the research directory using the native logs generated in [timed](../timed/PLAN.md), run the following sequence. The [steering experiment](../warm/PLAN.md) explains the warmup dependence and the [bounded repeat](../valid/README.md) withdraws the resulting performance claim.

```sh
python3 -B frozen/build_freeze.py
python3 -B frozen/intervene.py
python3 -B frozen/boundary.py
python3 -B frozen/report.py
```

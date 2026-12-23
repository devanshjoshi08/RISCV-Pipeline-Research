# Paired ranking check

The [fixed design](PANEL.md) and digest predate these 24 runs. The scheduler is the upstream CBP version. The only injected delay is an extra cycle after the declared conditional. Each algorithm uses its submitted sources and default random state. Two-lane decoding remains data independent. Inputs and archive digests, branch totals, treatment thresholds and prediction-stream hashes are in `panel_pairs.csv`. All four architectural PC, ordinal and label streams must match for each input. The paired analysis in `panel_results.csv` uses differences of PIP minus RUNLTS. Negative favors PIP. The sign is distinct from per-predictor trial minus baseline timing shifts.

```sh
shasum -a 256 -c panel_preregistered.sha256
python3 -B panel.py > repeat_pairs.csv
python3 -B panel_score.py repeat_pairs.csv > repeat_results.csv
cmp panel_pairs.csv repeat_pairs.csv
cmp panel_results.csv repeat_results.csv
```

## Outcome

The primary winner remained PIP. The combined conditional error count over 12 million measured architectural instructions changed from 28,276 versus 29,166 to 28,211 versus 29,224. Every domain kept its error-count winner. Each predictor saw the same 1,513,170 conditional outcomes.

| Window | Error gap before | Error gap after | Cycle gap before | Cycle gap after |
| --- | ---: | ---: | ---: | ---: |
| Compression | −571 | −621 | −1,208 | +1,828 |
| Integer | −1,351 | −1,403 | −5,422 | −6,589 |
| Floating point | +159 | +159 | +4,200 | +4,200 |
| Infrastructure | +531 | +488 | +4,958 | +4,954 |
| Media | +229 | +236 | +4,375 | +4,491 |
| Web | +113 | +128 | +1,383 | −1,467 |
| Pooled | −890 | −1,013 | +8,286 | +7,417 |

The secondary total cycle winner remained RUNLTS. PIP changed from 4,281,248 to 4,276,981 cycles and RUNLTS from 4,272,962 to 4,269,564. Two window-specific cycle winners changed in opposite directions. PIP lost its small compression cycle advantage and gained a similarly small web advantage. The panel deliberately perturbed timing, so these reversals cannot be attributed exclusively to random numbers.

The single extra cycle changed 2,459 PIP directions, comprising 1,197 newly incorrect and 1,262 corrected, and 3,000 RUNLTS directions, comprising 1,529 newly incorrect and 1,471 corrected. This demonstrates cancellation. The pooled error gap moved by 123 errors, or 0.01025 MPKI. This displacement is a single deterministic contrast on the selected windows. It is neither a noise floor nor a statistically established threshold for accepting future predictors. Gaps between two different predictors do not directly measure the stability of a fine-grained ablation. The six domains were chosen before replay and share input members with earlier experiments.

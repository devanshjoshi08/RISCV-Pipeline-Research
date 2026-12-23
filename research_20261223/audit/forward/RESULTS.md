# Independent forward checks for a stale conditional distribution

The predeclared design is in [PROTOCOL.md](PROTOCOL.md). This is inference on discrete code IDs using the released decoder weights and recorded unconditional prefixes. No audio was generated. The matched one-step experiment is independent of the PI's reverse-conditioned estimator. It shares the forward model primitives and numerical data.

## Matched contexts

174 of 992 fresh six-bit weight proposals rejected. Each erroneous vector was corrected once by conventional joint positive surplus and once by the balanced binary product rule. The latter used a mean 2.78 changed IDs versus 7.88 for joint sampling. Across 1,024 fresh proposal draws per site, the conditional one-step results were

| Next proposal source | Conventional | Product |
|---|---:|---:|
| Target logits after incorrect vector | 0.1675 | 0.4325 |
| Six-bit logits after incorrect vector | 0.1598 | 0.4047 |
| Six-bit logits after correction | 0.8174 | 0.8202 |
| Previous target logits | 0.0504 | 0.0481 |

For the first row, the paired gap was 0.2650, with descriptive 95% bootstrap interval [0.2442, 0.2869] resampling 32 whole lanes. It was positive in all 32. Actual acceptance by a separate gate was 0.1669 versus 0.4320. On the first draw per site alone it was 0.1667 versus 0.3793. The repeated draws estimate one conditional overlap accurately. They do not create new sequences. The baseline with recomputed six-bit logits remains much stronger. No throughput implication follows without relative computation cost.

The unmodified histories and duplicate branches reproduced each of 23,822,336 reference logits per precision. The initial compiler default allowed multiply-add contraction and failed this check at a maximum discrepancy of 1.39e−4. That run produced no accepted evidence. Matching the archive's `-ffp-contract=off` solved the discrepancy. Retain the [initial log](initial-fma.txt) for provenance.

## Actual single-proposal rounds

Six policies on the first 16 recorded prefixes each emitted exactly 32 further token rows. The same random streams were keyed by absolute time and lane, with independent streams for the proposal, acceptance and correction. The recurrent reference recomputed both actual and incorrect contexts and copied only the actual row's cached keys and values forward. It verified every paired row with identical inputs, the warm prefix and first active logits. The table gives analytic work charges on those realized paths. The diagnostic evaluator itself did extra work to compute both branches.

| Policies | Target calls / rows | W6 calls / rows | Longest W6 refresh | Borrowed accepts |
|---|---:|---:|---:|---:|
| Joint fresh | 284 / 557 | 273 / 489 | 2 | – |
| Product fresh | 283 / 558 | 275 / 490 | 2 | – |
| Joint borrow once | 300 / 592 | 247 / 488 | 3 | 12 / 45 |
| Product borrow once | 296 / 581 | 242 / 486 | 3 | 18 / 43 |
| Joint borrow repeatedly | 319 / 631 | 197 / 478 | 12 | 27 / 115 |
| Product borrow repeatedly | 306 / 603 | 211 / 488 | 10 | 31 / 86 |

An exact W6 refresh incurs all intervening committed rows. Repeated product reuse saved 64 W6 invocations relative to fresh product but saved only two W6 rows, while adding 23 target invocations and 45 target rows. This is a stronger hurdle than counting calls alone. The short panel cannot establish speed or the best scheduling policy. Repeated reuse also faces a different distribution after older rejections. Absolute trial counts are small.

## Reproduction

Both scripts run from here with one BLAS worker and redirect output to this directory. Model and archive paths resolve relative to ../../frontier/music while the programs run.

```sh
sh run.sh > independent.csv 2>independent.log
python3 score.py independent.csv
sh series.sh > series_trial.csv 2>series_trial.log
cmp series_trial.csv series.csv
python3 seriesscore.py
```

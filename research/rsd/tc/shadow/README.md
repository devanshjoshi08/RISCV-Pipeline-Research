# Same predictors, different speculative execution

[Design](DESIGN.md) · [Raw comparisons](scores.csv) · [Summary](report.txt) · [Counter checks](check.py)

## First finding

A passive predictor can win on either execution and lose when it drives fetch. All eleven programs finish with identical architectural branches and registers. Each row below uses the same dynamic fetch and update schedule for both tables. Only the leading table determines the next fetch. The diagonal cells are the actual errors in the separate runs.

| Table driving RSD | Raw table errors | P12 table errors | P12 minus raw |
|---|---:|---:|---:|
| Raw | **59,019** | 58,743 | −276 |
| P12 | 59,835 | **59,302** | −533 |

Comparing the diagonal gives **283 additional errors** and 0.254% more cycles. Swapping the predictor on the raw trajectory saves 276 errors, then switching to the P12 trajectory adds 559. Switching trajectory first adds 816 errors and then swapping the predictor saves 533. The arithmetic is exact on these observations. These are conditional predictions, not separate executions of the passive alternative. They do not establish which state transition caused a change, or what the passive table's cycle time would have been.

The [instrument](patch.py) carries two 30-bit snapshots, the passive direction and the conditional-target-hit flag through the same checkpoint machinery. Both tables see the leader's prediction at an admitted update, or the actual resolved bit at repair. They are updated on identical service events, including speculative work. This **doubles model state for measurement only**. No combined-predictor deployment is proposed. The active arms reproduce every original summary field, saved history and retired prediction. On the shared path, the decoded P12 suffix and raw 29 bits match at every retirement. Across independently driven paths they disagree on 420,839 of 1,694,191 comparisons.

## Second finding

On the raw trajectory, 333,393 fall-throughs lack a conditional BTB hit. Replaying all retired conditional bits disagrees with the saved 29-bit suffix 1,454,184 times. Replaying only conditional hits and actual taken branches reduces disagreements to 428,201. That filtered replay still does not model each packet, wrong-path event or recovery.

The [target-fill change](target.py) writes resolved fall-through targets into the existing BTB, retaining separate information for control flow and never redirecting on a computed fall-through target. It reduces unmarked fall-throughs to 2,260 and raw disagreements to 471,237 under a raw leader. This increases training traffic to 1,935,971 requests including 713,334 extra non-taken updates, with zero recorded queue overflow. A changed target signal and write traffic are uncosted. It is an intervention on BTB contents, contention and branch admission together.

Under that policy P12 uses 0.238% fewer cycles than its matched raw control, a difference of only three total direction errors. The altered raw control itself costs 0.901% more cycles than the original. The combined change still loses against the original raw control. This is a failed end-to-end fix. In particular, reducing disagreement with retired history is insufficient evidence of a performance gain.

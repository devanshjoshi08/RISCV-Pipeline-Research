# Which component explains the difference?

[Design](DESIGN.md) · [All comparisons](analysis.txt) · [Source and log audit](../audit/verified-banks.txt) · [Unpadded](0/summary.csv) · [+4](4/summary.csv) · [+64](64/summary.csv) · [+256](256/summary.csv)

We ran 13 configurations across 11 programs and four code layouts, giving 572 runs. An independent parser checked raw outputs and repeated the E14 and E16 control comparisons. All 88 unchanged cases matched. The source-level comparison found only two forced choices in the generated direction module. The archived CSV field local refers to the **PC-only bank** of the hybrid. It does not use local branch history.

## Separating selection and jump effects

The PC-only and global banks of the hybrid contain 512 and 1,024 two-bit counters, respectively. Both update in every hybrid arm, including forced selection. The chooser uses 512 additional counters. The standalone PC and gshare controls use 2,048 counters and gshare shifts its history index one bit relative to the hybrid global bank. The in-hybrid comparisons therefore test selection with a more consistent implementation. Changing selection can still alter the future stream of training events and speculative state.

In mode 2 a nonconditional BTB hit always predicts taken. Only conditionals train the direction predictor. This jointly changes lookup behavior and update traffic. The target buffer and return handling still matter. Repeated measurements on the same layout are not independent observations. Cycle ratios use equal geometric weights per layout and per program.

| Comparison across all programs | Stock jumps | Mode 2 | Mode 2 with clearing |
|---|---:|---:|---:|
| Tagged relative to hybrid | −0.654% | −1.070% | −1.052% |
| Hybrid relative to its PC-only bank | −6.283% | −6.126% | Unmeasured |
| Hybrid relative to its global bank | −6.082% | −4.736% | Unmeasured |
| Hybrid relative to the faster bank chosen per program in hindsight | −0.855% | −0.274% | Unmeasured |

- **Counterexample to a uniformly useful chooser.** With mode 2 on ud, the chooser used 7.544% more cycles than the forced global bank by geometric mean. Over the four layouts the differences were +4.965%, −1.230%, +13.775% and +13.405%. Corresponding retired conditional direction errors changed by +597, −70, +1,147 and +1,205. On slre the chooser saved 14.06–18.33% against forced global and made fewer direction errors in every layout. The forced-PC arm was also slower than the chooser on average for slre. Different PCs, training order and mapping could account for the contrast.
- **Changing memory state did little to this comparison in aggregate.** Tagged versus hybrid under mode 2 flipped sign on five of 44 images with clearing. None crossed 1% on both sides. The aggregate tagged advantage changed by about 0.018 percentage points. Some individual differences still matter. For example the picojpeg +256 image changed from a 0.114% tagged advantage to a 1.649% deficit.
- **The reference matters.** Tagged used 3.988% fewer cycles than fresh g10 in mode 2, yet lost to the hybrid on seven of 11 program means. Neither tagged nor hybrid beat every tested alternative by 1% on every layout of even one program in this mode. Picking the better of the two in hindsight for each program would save only 0.182% relative to always using the better fixed design. Even choosing separately per binary saves only 0.231%. This bounds whole-run selection between these measured trajectories, without bounding a design that changes individual branch decisions.

No model charges extra ports, lookup delay, energy or layout area. The direction-error probe matches retirement totals, and these runs do not record per-PC prediction errors. Inferring individual branch behavior or describing the tagged control as a full high-performance TAGE would exceed the evidence.

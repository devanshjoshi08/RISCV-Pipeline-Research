# Does changing which table learns the exception help?

**Retain this as a negative design result.** Compact TAGE improves on the last eight programs, but the improvement does not carry over to the ordinary three-way loop baseline. The first rule can prevent a predictor from ever learning. Correcting that problem removes the four-way loop result.

[Protocol](PLAN.md) · [Fallback](FALLBACK.md) · [Prior research](prior.md) · [Independent audit](review.md) · [Reproduction](REPRODUCE.md) · [Interactive comparisons](../results.html)

## Fixed comparisons on the final eight applications

Both histories use 30 bits. Each learner uses 4,096 logical bits, with the loop state paid for by reducing the bias table or sharing hysteresis. The first rule routes a missed periodic exception directly to the longest bank and protects shorter training state. The fallback keeps the direct allocation but lets the shorter provider train. Neither changes the lookup. See the [service cost](cost/README.md) for the additional control path, and the [hazard](FALLBACK.md) for an exact conflict trace.

Each entry is 100 times the geometric mean of the candidate-to-control cycle ratios minus 100. Negative is favorable. The same-rule column isolates encoding with the training change enabled in both arms. The next column compares the whole intervention with the corresponding ordinary raw learner. The last column holds a single competitive control constant. The ordinary three-way design had the lowest geometric mean among the three raw designs on the original 26 programs.

| P12 training | Table | Same-rule raw | Ordinary raw, same table | Ordinary raw, three-way loop |
|---|---|---:|---:|---:|
| Ordinary | Compact | +0.158% | +0.158% | +2.414% |
| Ordinary | Three-way loop | −0.140% | −0.140% | −0.140% |
| Ordinary | Four-way loop | +0.531% | +0.531% | +0.697% |
| Suppress | Compact | −1.654% | −1.322% | +0.901% |
| Suppress | Three-way loop | −0.297% | +1.121% | +1.121% |
| Suppress | Four-way loop | −1.984% | −0.675% | −0.510% |
| Fallback | Compact | −1.191% | −1.517% | +0.701% |
| Fallback | Three-way loop | +0.045% | +0.389% | +0.389% |
| Fallback | Four-way loop | +0.384% | +0.197% | +0.363% |

* The prespecified three-way comparison with suppression favors P12 by 0.297% with five wins, one tie and two losses. Single-program omission spans −0.743% to +0.171%. P12 adds 9,525 summed cycles even as the geometric mean improves. The intervention slows the raw three-way control by 1.423%. Keeping the original raw learner as reference changes the result to a 1.121% regression.
* The four-way suppression gain of 0.510% against the fixed three-way control reverses under single-program omission. The [counterexample](conflict.csv) rejects a guarantee of learning. With fallback, all three designs use more cycles than the fixed raw three-way control on these eight programs and on the mixed 45-program set.
* With no loop table the fallback's 1.517% reduction relative to ordinary compact raw on the final eight is real within this model. On the preceding eleven programs the same contrast is a 0.228% increase. Time at a realized system clock is unknown. The logic for the new training policies has no integrated physical timing result.
* With ordinary three-way prediction, removing GSM changes the final eight result from −0.140% to +0.941%. [One learned memory entry](memory/README.md) explains why the native GSM comparison is sensitive. The [correct-path experiment](TRACE.md) reports accuracy separately from processor cycles.

The [program-paired scores](results.csv) cover all three cohorts and controlled inputs. [Every original budget control](budget.csv) includes the pooled suite, where the 26 development programs carry the most weight. [Independent scores](independent.csv) add high-precision arithmetic, break-even clock changes and a sensitivity excluding both setup-heavy programs. [All transfer jobs](transfer.csv) and [fallback jobs](transfer_back.csv) include service counts. The [development runs](development.csv) and [fallback repetitions](back.csv) do not supply additional unseen cases. Counts labeled direct include attempts even when replacement fails.

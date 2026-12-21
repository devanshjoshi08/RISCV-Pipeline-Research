# Does the short readout need distance?

[Plan](PLAN.md) · [Independent calculations](../independent/FIXED.md) · [Mapped logic](../thresholdcost/README.md) · [45](old45_summary.csv) · [Nine](new9_summary.csv) · [Eight](confirmation_summary.csv)

The implemented control flips bits 29 and 30 when the low 32 bits repeat at lag 12. It agrees with the [literal readout](../quant/README.md) before eligibility and at saturation. It never examines older history. It therefore changes address collisions but cannot distinguish equal native 32-bit histories. The existing matched loop builds, rates and training checks apply. The 186 additional jobs use exposed programs.

| Candidate and comparator | Original 45 | Next nine | Last eight |
|---|---:|---:|---:|
| Fixed vs ordinary raw | −0.00282% | −0.08235% | −0.06410% |
| Fixed vs raw, full loop on both | −0.12425% | −0.07081% | −0.01977% |
| Literal vs fixed, full loop on both | −0.03191% | −0.12141% | +0.00190% |
| Literal vs fixed, exit only on both | −0.01558% | −0.08908% | −0.02752% |

These are changes in geometric-mean cycles at constant clock. The comparison with the full override is especially revealing. On the last eight, fixed saves 83 direction errors versus raw and literal saves 52. Literal costs 0.00190% more cycles than fixed with three wins, three ties and two losses. Omission of one test gives −0.02427% to +0.03046%. There is no evidence for a dependable ordering here. The count can matter on some applications. Its presence is unnecessary for the sign of the average observed benefit.

## Reproduction

Use absolute fresh directories with [the usual prerequisites](../core/README.md). Use BATCH, NINE and FINAL from the [original](../inputs/README.md), [second](../newapps/README.md) and [third](../finalapps/README.md) sets. PACK starts empty. The final comparisons regenerate the tables from the archived logs.

```sh
set -eo pipefail
bash run.sh "$Z/threshold" "$BATCH" "$NINE" "$FINAL"
for g in old45 new9 confirmation;do
    python3 -B score_fixed.py "$g" pack "$Z/threshold" "$PACK"
    for k in results summary; do python3 -B score_fixed.py "$g" "$k" | cmp - "${g}_$k.csv";done
done
```

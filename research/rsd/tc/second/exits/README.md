# Does the readout complement an exit-only loop predictor?

The [additional comparison](PLAN.md) follows the [confirmation](../blind/README.md). All 62 programs were exposed before adding these two variants. The 124 new jobs keep the same guarded exit rule and logical table budget. Only the 32-bit history readout changes.

| Cycle change from exit-only with raw history | [45 programs](old45_summary.csv) | [Next nine](new9_summary.csv) | [Last eight](confirmation_summary.csv) |
|---|---:|---:|---:|
| Literal | −0.03170% | −0.17663% | −0.02115% |
| Quantized | −0.01765% | −0.12712% | +0.04023% |

Literal adds 276 direction errors across the first 45 while slightly reducing mean cycles. The delta_mpki column averages per-application rates. For this comparison it is −0.002870, while pooling instructions gives +0.012196. On the nine the largest saving is COBS at 1.295%. On the eight it saves 49 errors with three faster programs, three ties and two regressions. The median cycle change is zero and the single-omission range is −0.04530% to +0.01972%. Omitting rectpack reverses the sign. FastLZ moves from the biggest gain with full override to a 0.148% regression here. The rule and encoding interact. Choosing a different rule on each program would give a misleading estimate of deployable performance.

## Reproduction

Use the [guarded readout builds](../quant/README.md), [original](../inputs/README.md), [nine](../newapps/README.md) and [supplemental](../finalapps/README.md) input directories. Use absolute paths and an empty PACK directory. The final loop verifies the archived results without a rebuild.

```sh
set -eo pipefail
bash run.sh "$Z/exits" "$Q/loops" "$BATCH" "$NINE" "$FINAL"
for group in old45 new9 confirmation; do
    python3 -B compare.py "$group" pack "$Z/exits" "$PACK"
    for k in results summary; do python3 -B compare.py "$group" "$k" | cmp - "${group}_$k.csv"; done
done
```

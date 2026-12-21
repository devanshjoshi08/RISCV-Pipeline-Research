# Does cost ranking help a real statistical corrector?

**Reject this selector.** Learning which answer wins was more useful than multiplying the win by elapsed time. Across 24M measured instructions, time-weighted utility took 11,258 more cycles (+0.139%) than plain utility and left 206 more errors. It won two of six categories. The penalty survives removing each category in turn, ranging from +0.058% to +0.186%. Against full TAGE-SC-L the weighted choice lost 1.331%. The [frozen criteria](PLAN.md) failed.

| Answer used | Times SC permitted | Changes vs intermediate | Fixes | Harms | Final misses | Simulated cycles |
|---|---:|---:|---:|---:|---:|---:|
| Always use full TAGE-SC-L | 2,926,519 | 21,237 | 13,983 | 7,254 | 74,257 | 7,993,646 |
| Always use TAGE plus loop | 0 | 0 | 0 | 0 | 81,057 | 8,158,043 |
| Rank intermediate misses | 326,925 | 5,520 | 3,670 | 1,850 | 79,298 | 8,113,538 |
| Rank intermediate miss duration | 334,313 | 5,274 | 3,563 | 1,711 | 79,277 | 8,114,377 |
| Rank net corrector wins | 228,380 | 6,470 | 4,470 | 2,000 | 78,565 | 8,088,770 |
| Rank delay-weighted net wins | 278,274 | 5,936 | 4,119 | 1,817 | 78,771 | 8,100,028 |

The weighted policy used 49,894 more permissions than plain net wins but made 534 fewer changes. It corrected 351 fewer mistakes and caused 183 fewer. Its score table also saw 459 nonzero-entry evictions vs 189 and 11 saturations vs zero. These differences describe the mechanism on its own trajectory. They cannot isolate a causal effect of evictions. Weighting intermediate errors by time also lost 839 cycles to simply counting errors. No selective rule beats unconditional use.

## What was tested

At prediction, the [router](route.hpp) sees the reference TAGE plus loop answer and the final statistical corrector (SC) decision. At execution it observes the outcome and elapsed time. It cannot see future outcomes when selecting the issued answer. For the utility policies each successful SC reversal adds one or its delay and each harmful reversal subtracts the same quantity. Votes that agree make no utility update. The highest 16 positive scores get up to 512 permissions per 4,096 predictions, starting at cold start. Sorting precedes halving. The actual frequency varies. Earlier [ideal interventions](../cost/README.md) used fixed assignments learned from the original path, a longer history, aligned block starts after warmup and perfect answers. This live test replaces several assumptions at once. It tests the new rule directly and cannot isolate which assumption caused the difference from ideal results.

Four selective policies share the same 20,480-bit score array and 1,024 bits for the selected PC list before control and tracking. Empty scores do not require a valid bit. Neither these structures nor the extra in-flight state are free. The [independent review](AUDIT.md) discusses possible metadata cost and same-tick feedback. Both answers are computed, and the reference update recomputes its internal prediction. Selection does not establish savings in power or storage. There is no implemented 256-way ranking hardware, charged scheduling delay, physical timing result or validation on a speculative RISC-V front end. The [prior record](PRIOR.md) rules out general penalty-sensitive allocation as a novelty claim.

[All 72 trials](runs.csv) · [Summaries](summary.csv) · [Leave-one-category-out checks](../sensitivity.csv) · [Complete logs](logs.json.xz). Offline use `python3 -B check.py` here. Every stock output matches the original after removing the diagnostic line. The [unit test](test.cc) exercises delayed training, both signs, ordering, the 512-permission boundary, collisions and score saturation. The [guide](../README.md) gives collection and audit commands.

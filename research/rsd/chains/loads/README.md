# Can older load observations supply late operands?

**Both tests fail.** The [plan](PLAN.md) requires 10% of expensive-miss ticks pooled and in at least four categories per test. Only pilot FP and web clear 10% for the single-load test with unrestricted source PCs. Only web does so with the same PC. No category clears the paired test. The corrected schedules give the same decisions.

## Exposure credited

Use the [frontier windows and deadlines](../frontier/README.md). For each missed conditional taking at least 32 ticks, [input.cc](input.cc) follows latest register inputs to the first load still pending four ticks after prediction. Independently, the pair test requires exactly two outstanding loads at that cut and at most four class-0 producers with no unsupported or unknown inputs. These are structural pairs. The trace does not identify the actual comparison.

A candidate is a single-piece load of 1–8 bytes writing a register below 32. Its address must be available by branch execution minus eight ticks, using issue + 1 as the proxy. Search earlier scalar loads in reverse program order at identical byte address and length, rejecting candidates before an intervening overlapping store. Compare the first available candidate's recorded destination value against the current one. Equality is checked retrospectively. A pair requires success for each load.

| Profile | Expensive ticks | One path match | Same PC | Pair eligible | Both match | Both same PC |
|---|---:|---:|---:|---:|---:|---:|
| [Pilot stock](../pilot/loads_summary.csv) | 2,820,888 | 229,558 (8.14%) | 77,981 | 1,095,331 | 25,845 (0.92%) | 11,680 |
| [Pilot corrected](../pilot2/loads_summary.csv) | 2,819,295 | 231,228 (8.20%) | 79,890 | 1,093,193 | 26,094 (0.93%) | 11,811 |
| [Reserved stock](../reserved/loads_summary.csv) | 2,574,605 | 58,188 (2.26%) | 15,027 | 723,594 | 707 (0.027%) | 186 |
| [Reserved corrected](../reserved2/loads_summary.csv) | 2,576,385 | 61,717 (2.40%) | 15,647 | 720,034 | 672 (0.026%) | 112 |

Every entry credits the entire branch age in ticks. [verify.py](../verify.py) gates on any-PC `match` and `both`. The plan mentions same-PC association, so the table also reports that restriction for each load individually. The two tests can overlap. The seven single-load states in order are absent or ineligible, address late, previous data late, store barrier reached, value differs, value matches and no prior candidate. The last state alone accounts for 49.97% and 52.62% of corrected pilot and reserved ticks.

## Limits

- Already returned data can still score. In corrected pilot and reserved, respectively, 94,217 and 1,894 single-match ticks have current data by the deadline. Among paired matches, one current value is already ready on 26,004 and 672 ticks. Recheck the archived `loads` rows with zero-based columns. For column 9 equal to 5 test column 7 ≤ column 2 minus eight. For columns 20 and 21 both equal to 5 use the earlier of columns 18 and 19. Sum column 2 minus column 1.
- In corrected pilot and reserved, only 6.98% and 0.49% of total expensive ticks have the selected load's address available by prediction +4. An upstream load has service ≥16 ticks on 58.54% and 36.77% of ticks. The walk omits store forwarding dependencies. These flags overlap. The archived summaries use issue timing, without a separate address-operand-ready breakdown.
- The scalar filter cannot distinguish exact load opcodes or extensions. Full destination equality, perfect mapping, unbounded history and observed stores provide a diagnostic. No coherence validation, speculative traffic, lookup costs or measured speedup are included.

Run the [shared offline checks](../frontier/README.md) to reproduce the tables.

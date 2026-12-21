# Early memory requests from prior load addresses

**Stop this address prediction route.** Trying both observed-line reuse and byte stride on every load reduced modeled resolution time by 1.08% in the corrected pilot and 2.16% in the corrected reserved set. Three of six categories reached 2% in each set. The [screen](PLAN.md) required 5% pooled and four categories at 2%. The original scheduler gave the same decision at 1.09% and 2.16%.

| Corrected set | Union requests | Loads with a matching line | Expensive mistakes helped | Local ticks saved / total | Perfect line at fetch |
|---|---:|---:|---:|---:|---:|
| Pilot, 12 windows | 7,466,290 | 3,938,529 | 3,055 / 16,012 | 30,493 / 2,819,295 | 26.39% |
| Reserved, 6 windows | 4,284,025 | 2,051,096 | 4,078 / 20,895 | 55,665 / 2,576,385 | 19.17% |

Stride alone saved 27,750 and 50,293 ticks. Floating point supplied 43,008 of the 55,665 reserved ticks. The merged load labels retained 93.58% and 98.69% of the all-load union gains at 33.54% and 25.90% of the requests. Both met the 75% retention target, exceeded the 25% request budget and saved fewer ticks than tagging the longest-service load. Advancement also required beating both simple tags on total gain and gain per request. Neither merged nor quantized labels passed the [combined criteria](decisions.csv).

## Method and limits

Each window warms for 400,000 instructions and scores two million. Count each load piece at its PC, including separate pieces of the same instruction. At fetch, reuse the latest program-order address with issue plus one strictly before fetch. Stride requires its immediate predecessor also available and projects the byte difference across the ordinal gap. Stable stride requires two equal consecutive differences. The union requests each distinct forecast 64-byte line once and credits at most one match per load piece. See the [independent census](../address_audit/README.md).

For the selective variants, each expensive direction mistake marks a load PC only after execution, strictly before another fetch can use it. Tags never expire. Compare the first load and longest service on the latest-input path, [merged and quantized labels](../credit/PLAN.md), and the prior hindsight-best single load. Mistakes qualify at 32 ticks from prediction to execution.

The [model](model.cc) holds fetches and observed issue waits fixed. For a matching line it takes the earlier of ordinary completion and the later of recomputed issue plus four or load fetch plus two plus observed service. Only register ancestors still pending at branch fetch plus four are replayed. Earlier completed ancestors remain fixed even when an earlier request could have changed them. Perfect-line results therefore describe this local model. It omits store dependencies, changed cache occupancy, bandwidth contention, pollution and changes to subsequent fetches. The sums do not measure processor cycles saved.

## Reproduction

Run `python3 -B check.py` here to check [window counters](results.csv), [aggregates](summary.csv) and decisions. To rebuild from matching timing files, run `python3 -B check.py --write "$ROOT"` in a disposable copy. It compiles C++17 and verifies input hashes under `$ROOT/{pilot2,reserved2,pilot,reserved}/WINDOW/timing.bin`. The suffix 2 identifies the [corrected scheduler](../scheduler/PLAN.md).

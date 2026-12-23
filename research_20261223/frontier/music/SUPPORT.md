# Why truncation matters

`sh overlap_law.sh` reproduces the sampled joint trajectories under [MusicGen](EXACT.md) and [Parler](NINE_RESULTS.md), asserting the original counts of waves, corrections and changed heads. For each of the 1,280 reached positions it records the actual proposal and target distributions used in verification. No stale slot after a correction enters that wave's sample. The joint overlap estimate conditions on a proposal in the intersection of the two supports, uses 1,024 fresh independent draws, then multiplies by the exact proposal mass of that intersection. The independent overlap is the product of head overlaps. Both are expectations on states reached by the original binary joint policy. Counterfactual trajectories would reach different states.

| Model | Support | Q mass outside P | P mass outside Q | Joint upper bound | Joint estimate | Independent |
|---|---|---:|---:|---:|---:|---:|
| MusicGen | All | 5.11% | 0.04% | 94.89% | 26.57% | 10.01% |
| MusicGen | Top 50 | 58.31% | 52.71% | 39.51% | 16.45% | 8.82% |
| Parler | All | 1.36% | 0.52% | 98.42% | 21.06% | 7.39% |
| Parler | Top 50 | 85.12% | 84.82% | 14.21% | 8.01% | 4.02% |

The [upper bound](overlap_delta.csv) averages the smaller per-state shared-support mass across P and Q. It applies to any coupling for those fixed proposal distributions. Even the full vocabulary can have zero mass under finite tickets. Top 50 constrains both overlap and the chance of avoiding work. Changing only stale proposal top-k and temperature on [CPU correction pairs](../../rescore/PLAN.md) left the original choice as the highest training overlap for both models among [54 configurations](truncate.csv). Run `PYTHONDONTWRITEBYTECODE=1 sh metal.sh truncate.py > truncate.csv` and `python3 score_truncate.py`.

For [direct cancellation](DIRECT.md), each common group rank outside the independently matched rectangle is skipped by exactly one path. Therefore the expected number of repairs per position equals the joint overlap minus the independent overlap. Including the first nontrivial edge for each tuple correction gives an expected count of nontrivial product edges equal to one minus the independent overlap. This bounds average repairs below one. It gives no equivalent bound on peak latency or parallel execution time.

# Branch and load interactions in a fixed timing graph

This is an analysis surrogate without wrong-path activity, dynamic arbitration or timing-dependent predictor feedback. It is not a cycle simulator. A perfect-action ranking indicates where to test real hardware and may not correspond to an implementable policy.

## Inputs and recovery model

Build `make probe` here. The adjacent branches/simref.py locates and validates 6 CBP AArch64 macro slices and 14 SPEC26 x86 prefixes. Reads via ../trace.hh and ../cross/v2.hh. Conditional labels from ../cross/.stage/ref.h and ../../branches/refbp.h, 64-record feedback approximation. The first third of every sample trains simple predictors offline, labels stop at that cut. Test on the last two thirds, frozen. The final branch boundary is omitted. Score summaries exclude windows with fewer than 100 test misses, leaving 18. Service and interaction screens retain all 20 unless noted.

With i a one-based macro index, R rename, D completion, C commit, W=6 and ROB=384, use the following longest-path recurrences. C0 and R0 are 0. Absent predecessors are omitted.

```
R_i = max(R_[i-1], R_[i-W]+1, C_[i-ROB]+1, D_[i-1]+10 if previous conditional is mispredicted)
I_i = max(R_i+2, D_inputs)
D_i = max(I_i + latency_i, D_prior_fill, D_prior_store+1)
C_i = max(C_[i-1], C_[i-W]+1, D_i)
```

Model latency is 1 except CBP slow/FP at 3 and loads at 4/13/42/170 cycles via program-ordered 8-way recency arrays (32 KiB, 512 KiB, 8 MiB). First read and write starts only, store dependency at line granularity. Only loads allocate. A previous fill edge ties a tag hit to the completion of the load that allocated it. Fixed branch and memory order, unlimited issue, no wrong-path fill, no indirect targets, no store buffer or bank timing, and simplified x86 register mapping. Absolute delays may be badly biased. In particular a program-order line-fill dependency can overconstrain a younger load.

## Exact within this surrogate

A redirect corresponds to one optional edge D_i to R_[i+1] of weight 10. Every path from source to sink crosses this macro cut exactly once. The best path avoiding this edge is the maximum of prefix(x) + w(x,y) + suffix(y) over all other edges crossing this cut. All other redirects cross their own cuts only. Range-max each nonredirect edge over its spanned cuts to recover these lengths in one forward/backward pass and a segment tree. In the original graph, if the best path via the candidate is A and the best avoiding it is B, the cycle value of correcting the miss or the cost of introducing it is max(0,A−B). A late correction at R_i+L retains a penalty and can save no more than max(0,D_i−R_i−L). Summing individual corrections is not equivalent to joint action. Selected interventions rerun the whole graph.

service.hh uses two cuts per macro. The first lies between I and D, isolating one load-latency edge. The second is the redirect cut. The same crossing-edge maximum prices any individual latency reduction. The method requires a genuine topological cut. Dynamic issue or memory ordering that sends an edge from a younger to an older macro invalidates this ordering. This is a specialization of [replacement paths](https://www.sciencedirect.com/science/article/abs/pii/S0167637704001373) and [slack analysis](https://research.cs.wisc.edu/multifacet/papers/isca02_slack.pdf), not a claim of novel mathematics.

```sh
CHECK=1 ONE=web_0_0 N=180000 python3 run.py cbp0_0
CHECK=1 ONE=web_0_0 N=200000 SERVICE=1 python3 run.py cbp0_0 > quick.check.csv
set -- cbp0_0 spec26
python3 run.py "$@" > normal.check.csv
FLAT=1 python3 run.py "$@" > flat.check.csv
SCORES=1 python3 run.py "$@" > scores.check.csv
SCORES=1 FLAT=1 python3 run.py "$@" > flat_scores.check.csv
AGING=1 python3 run.py "$@" > aging.check.csv
OVERRIDE=1 python3 run.py "$@" > override.check.csv
COUPLE=1 python3 run.py "$@" > couple.check.csv
SERVICE=1 python3 run.py "$@" > service.check.csv
python3 report.py normal.csv
python3 scoreview.py scores.csv 10
python3 ageview.py aging.csv front
python3 override_view.py override.csv
python3 interaction.py > interaction.check.csv
python3 couple_view.py couple.csv 4
python3 serviceview.py service.csv
```

Assertions check the baseline longest-path identity for every priced event. CHECK also matched 60 individual branch flips and 54 individual load reductions to independent full-graph reruns on short web samples. This validates implementation against the specified graph only.

## Outcomes

Median of per-prefix mean conditional misprediction resolution times is 57.4 cycles. Median mean marginal cost is 25.5 cycles, or 18.6 cycles recoverable when correcting at rename+2. GCC and zstd have 26.8% and 34.4% respectively of misses that are late (at least 16 cycles) but contribute zero marginal cost among such late misses. Perfect L1 reduces the median mean resolution age to 26.2 cycles and mean marginal cost to 19.1 cycles across the median prefix. These numbers are not interchangeable.

Training uses direct empirical frequency and mean-cost tables with additive shrinkage, exact model in score.hh. Features progressively add PC, TAGE direction/confidence and SC score, path, time since earlier misses and occurrences, occupancy, register ages/readiness, producer PC hashes, ancestry and nominal producer-chain metrics. A diagnostic time group uses actual resolution latency. Rank test records by estimated expected gain under hypothetical always-correct late redirection. The test rankings and exact quantiles are retrospective and share no hardware cost assumption. A 10% lookup budget captures mean 70.80% of summed marginal gain via front (PC/TAGE/path), 70.94% via ready, 71.45% via graph, 73.44% with timing. Joint ideal corrections reduce graph cycles 9.60%, 9.55%, 9.66% for front/ready/graph. With flat all-L1 they yield 8.07%, 8.27%, 8.29%. Waiting for branches to remain unresolved 4 or 8 extra cycles reduces front joint savings to 8.89% or 8.24%. A real direction-inversion heuristic uses posterior expected gain exceeding 1.5 times false-override cost. Graph features give 0.04% mean, 0.01% median cycle savings in this favorable model. Deprioritize as a correction mechanism. Related negative evidence on timing cues appears in [Constantinou et al.](https://arxiv.org/abs/2601.13804).

## Counterfactual normalization

[Constant and Sendag, Table III and equations 2–6](https://arxiv.org/pdf/2608.11380) define JSS as observed joint speedup divided by the product of isolated speedups. For base T and isolated savings b,m, independent additive costs already yield JSS = 1 + bm/[T(T−b−m)] above 1. This is a consequence of changing the denominator, not by itself proof of causal overlap. The multiplicative statistic remains correct for the stated product comparison.

For branch, memory and joint times TB, TM and TBM, define additive overlap I = T + TBM − TB − TM. Positive indicates overlapping cycle savings. Negative indicates complementarity. With isolated speedups a,b and JSS J, I/T = 1 − 1/a − 1/b + 1/(abJ). Recomputing from the seven Table III examples gives positive overlap in five and negative in two. Each sign survives ±0.005 rounding under independent bounds. In our 20 samples all six cases above JSS 1.06 have positive additive overlap too. The interaction.csv local rows compare normal vs flat using each run's own warmed prefix, including changes to fill constraints. The controlled experiments below lock warmup exactly.

## Dataflow and allocation challenge

couple.hh fixes warm history and changes latency only on selected first-level misses in the measurement window. The linked class is within 16 predecessor edges (register, fill, or store) and fewer than one ROB of macros before any actual measured conditional miss. This is a retrospective class. PC and 4K-instruction phase controls independently rotate membership within groups of identical latency, preserving counts. The all case keeps original fill dependencies; uncoupled removes them as well. denom=4 reduces each selected load latency by floor((lat−4)/4). The summary excludes prefixes whose perfect branch gain is below 1000 surrogate cycles. Mean full-memory additive overlap 5.07% of baseline conceals 7.21% for linked acceleration alone and −1.15% for other misses alone. In zstd, 0.36% aggregate reflects 8.99% linked compared with −7.30% other. The classes need not sum because accelerating them jointly can change the critical path. A 25% reduction retains mean 1.61% linked vs −0.24% other. This is a target for validation, not a causal attribution to actual hardware.

service.hh profiles first-third per-PC mean exact marginal quarter-discount credit separately per latency tier, with eight pseudo-observations of the tier mean. For evaluation grant a quarter discount to exactly floor(10% of events) per tier, ranking by training profile, uniformly hashed index, or hindsight marginal gain. Joint savings rerun all selected events at once. Fixed baseline TAGE labels yield 0.95% mean savings random, 1.80% trained PC, 2.50% hindsight. Removing half the original errors at a fixed index hash or all redirects changes the profile's utility little. Under perfect branch labels, TAGE-trained PC scores save 1.95% vs 1.97% for perfect-trained scores. TAGE hindsight transfers at 2.28% vs 2.99% for matched hindsight. Thus aggregate interaction need not change good PC-level choices. Hindsight individual ranking does not optimize the nonadditive joint objective.

## Further controls and decision

[Fields et al., MICRO 2003 §4.2](https://research.cs.wisc.edu/multifacet/papers/micro03_icost.pdf) already define the additive interaction with opposite sign convention and discuss loads feeding mispredicted branches. Neither the interaction formula nor the existence of this serial relation is new. Here the interesting diagnostic is cancellation between explicitly linked and unlinked misses inside a workload with little net interaction. Removing fill/store edges gives mean +5.79% linked and −2.71% complement. At 192 ROB / width 4, +4.73% and −0.83%. At 640 ROB / width 8, +9.23% and −1.19%. Zstd shows +11.40%/−7.65%, +5.82%/−4.70%, +12.16%/−6.59% respectively. This remains unverified in a dynamic simulator.

```sh
set -- cbp0_0 spec26
NOFILL=1 NOSTORE=1 COUPLE=1 python3 run.py "$@" > bare_couple.check.csv
ROB=192 WIDTH=4 COUPLE=1 python3 run.py "$@" > small_couple.check.csv
ROB=640 WIDTH=8 COUPLE=1 python3 run.py "$@" > big_couple.check.csv
FLIGHT=1 python3 run.py "$@" > flight.check.csv
FLIGHT=1 FUTURE=1 python3 run.py "$@" > future.check.csv
FLIGHT=1 POST=1 FIRST=1 python3 run.py "$@" > firstcontrol.check.csv
FLIGHT=1 POST=1 python3 run.py "$@" > fullpost.check.csv
HEAD=1 python3 run.py "$@" > head.check.csv
python3 flightview.py flight.csv
python3 headview.py head.csv
```

flight.hh examines register-consumer graphs to depth eight. At I+4, I+13 and I+42 cycles for the three miss classes, record estimated age, earlier outstanding demand count, visible consumer counts, worst branch confidence and oracle error flags on dependent branches. Ranks are ex post with the same service budget. The nominal state, fanout and confidence signals may leak label information through the correct-path-only dispatch frontier. A FIRST variant removes frontier span and caps consumer traversal at the first conditional following the load. FUTURE permits an entire ROB of future consumers. POST supplies calibrated PC/score weights and boosts a PC or state score toward the maximum available discount in proportion to estimated error probability. Timestamps and observations are fixed before actions and do not account for new demand visibility after speedups.

Mean nominal savings 1.80% PC, 1.93% state, 1.94% fanout, 1.95% confidence, 1.96% calibrated state boost. With FIRST, 1.84% state, 1.86% fanout, 1.89% calibrated boost. Giving oracle mispredicted dependent branches absolute priority gives 2.22% nominal but 2.10% with FIRST. The largest exceptions are concentrated on zstd. head.hh tests cheaper PC profilers inspired by [Ghose et al. ISCA 2013](https://people.ece.cornell.edu/martinez/doc/isca13-ghose.pdf). Historical frequency of delaying commit gives 1.56%, raw blocked cycles 1.44%, clipped cycles 1.50%, exact marginal training 1.80%. Mean 14.50% of isolated marginal cycle savings arise from loads that do not block in-order retirement at their own slot. Neither a dynamic-memory scheduling win nor a broad new hardware opportunity is established. Retain the sign-cancellation diagnostic and pivot.

**Calibration update.** This checkpoint preserves the original run. The x86 timing data omitted stack-pointer folding. Use [corrected controls and results](../steer/findings.md) for the recalculated panels. Other raw x86 results are potentially confounded.

## Store allocation sensitivity

Run `sh rfo.sh` in this directory to regenerate posted-write panels with SP_ENGINE=1. WA_CACHE unset preserves the historical demand-read-only graph. WA_CACHE=1 installs a missing store immediately at no cost. WA_CACHE=2 installs in program order with response max(store completion − 1 + service, prior response) for ordinary stores, omitting −1 for stores paired with a load. No store self-stalls. Read-modify-write to one line is one read lookup. Demand fills trace through chains of pending parent requests, including in both reverse recurrences. Late demand users wait on whole-line fill and store dependencies, so this remains conservative around forwarding. In [independent response-vector tests](../../memory/data/writecheck.sp1.csv) all 14 SPEC26 retirement spans matched in modes 1 and 2. First 200k Stockfish records with posted allocation again pass 60 internal full branch flip and 54 load discount checks. Under posted allocation over 20 traces, estimated aggregate interaction +4.68%, +7.27% linked and −1.49% complement. Per-tier quarter-latency discounts still save 0.96%, 1.79%, 2.57% assigned randomly, by frozen PC profile, or by per-load hindsight marginal respectively. Under perfect branches base-vs-rematched PC profiles save 2.00% vs 2.05%. RFO edges were held fixed in these demand service perturbations. Further [byte producer and forwarding correction](../writes/findings.md) matters for cycle interpretation.

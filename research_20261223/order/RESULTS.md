# Two-state speculative verification · 12:15 UTC

**Decision.** Keep as a latency observation with a small-batch crossover. There is no convincing advantage for the specific four-row output schedule over projecting only three rows, and batching two ordinary requests consumes the available parallelism here. Do not promote this as a stand-alone architecture contribution.

The [conditional argument](PLAN.md) for a known permutation is for the specified fixed-order, fresh-draft version of the conditional process. The timing experiment uses a **different schedule** with a direct first draw and a direct bonus token. Each later round proposes x at i from a stale prestate, evaluates the current state and the speculative x state together, and computes four projection rows in one call. Two verify i and score the possible bonus j. One scores k after x if i is accepted and the bonus is committed. The fourth scores j at the original state to seed the next proposal on rejection. On rejection the speculative bonus ticket has not been revealed. The next proposal uses independent randomness from this position, even though a discarded bonus may have already used the same ticket. The last partial round commits just the remaining positions. Remaining masked positions after the time cutoff use one terminal argmax pass.

[Serial2](two.py) obtains the needed third or fourth row after learning the decision, padding that launch to two. [Strict tests](strict.fixed.txt) verify compiled rows against separate compiled single-state evaluations and require bit-identical completions between these schedules. The three-row variant reuses the speculative next-position prediction even on rejection. That can change acceptance and the trajectory. The unpadded one-row baseline can change the target arithmetic. The model is the pretrained MDLM OWT checkpoint at short contexts. There is no generation-quality evaluation, claim for 1024-token contexts or equivalence to a real-valued sampler.

## Paired time ratios on M5

Entries are comparator elapsed time divided by four-row time. Above one favors the four-row schedule. See [protocol](PROTOCOL.md), [raw fixed run](bench.fixed.csv), [paired summary](bench.fixed.txt) and [independent follow-up](../audit/mdlm/patched/stats.txt).

| Comparator | 64 positions | 128 positions |
|---|---:|---:|
| Matched direct, two projected copies per step, launch group 4 | 1.180 | 1.178 |
| Serial2, same sampled sequence | 0.977 | 1.070 |
| Three rows, furthest proposal | 0.899 | 1.012 |
| Fastest matched direct per request, second panel | 1.236 | 1.098 |
| Fastest direct including unpadded, second panel | 1.168 | 1.039 |
| Two concurrent direct vs two concurrent speculative, separate panel | 0.989 | 0.974 |

Six timed texts in the first panel, four in the second. [Packed runs](../audit/mdlm/crossover.txt) were four pairs per length. These are local latency screens. The same machine, model, short lengths and partly reused workloads limit generalization. Unpadded or different-width calculations cannot be assumed identical. A single eight-row launch changes [176 first-wave FP16 logits at length 64](../audit/mdlm/locate.txt) and tens of thousands of integer counts. Splitting that projection into two four-row launches passes the observed direct checks.

## Scope of exactness

- The [integer law](tickets.py) defines a discrete 24-bit CDF for the compiled model. Check bounds, monotonicity and exact total before interpreting coupling. A normalized reference differs on [calibration](calibrate.txt) by up to about 0.00056 TV in this sample. A historical implementation under [early](early/) can overshoot the endpoint. Results named bench.csv, bench.txt and strict.txt predate the repair.
- [Audit](../audit/mdlm/ORIGINAL.md) found a zero-event failure. It was absent in the timed workloads. Run the terminal pass directly in this corner case. [Archived timed source](preedge/two.py) and [manifest](preedge/input.sha256) preserve the prior invocations. Use the current code for repeats. Empty and 1–3-event cases [pass](edges.txt) and the prior strict output was exactly reproduced.
- From the parent research directory, follow [checkpoint source](fetch.py) and run `sh order/fixed.sh check` and `sh order/fixed.sh run` on an MLX-capable Mac. The wrapper checks [current sources](current.sha256), sets MLX_ENABLE_TF32=0 and gives each repeat a fresh scratch/order path.

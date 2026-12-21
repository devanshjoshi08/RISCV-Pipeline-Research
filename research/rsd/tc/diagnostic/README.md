# Which repetitive streams benefit from the history word?

**The clearest gain occurs when one branch emits a repeated word of period 3, 4, 6 or 12 and then breaks the repetition.** In the range where raw history has a collision and P12 can distinguish the exit, P12 made 3,072 mistakes over 91,136 measured episodes. Raw history made 148,480 and the raw-history loop predictor made 149,504. Assigning each phase its own PC changes the result. Both P12 and the raw-history loop predictor then made zero mistakes over the corresponding 91,136 episodes.

These are constructed direction streams. The [frozen plan](PLAN.md) defines 1,800 combinations of word, length and PC layout. Each combination uses eight matched address placements. These placements are sensitivity checks on the same inputs. They supply no independent sampling evidence about application workloads. The [complete scores](sweep.csv) cover all 14,400 trials, with 137,335,808 measured conditional events per learner. The [summary](summary.csv) retains the shorter and longer regimes, final-event errors, and pairwise win, tie and loss counts.

## Comparing the learners

An episode repeats a primitive p-bit word m times and inverts its last bit. Let n = mp−1 be the number of unmodified directions before this event. One layout uses the same byte PC throughout and the split layout uses p distinct PCs, one per position. The following table reports **errors per episode** for 30+p ≤ n < 157+p, including errors before the final flip. The nondivisors are shown at the same lengths. Each trial measures 64 episodes after at least 32 warmup episodes and 300 outcomes.

| Periods | PCs | Episodes | Raw | P2 | P12 | Marker | Count | Loop + raw | Loop + P12 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | one | 16,384 | 1.000 | 0.0625 | 0.0625 | 1.000 | 0.125 | 0.000 | 0.000 |
| 2 | one | 15,360 | 1.000 | 0.133 | 0.133 | 1.933 | 1.000 | 1.000 | 0.133 |
| 2 | split | 15,360 | 1.000 | 0.133 | 0.133 | 1.000 | 1.000 | 0.000 | 0.000 |
| 3, 4, 6, 12 | one | 91,136 | 1.629 | 1.506 | 0.034 | 1.506 | 1.000 | 1.640 | 0.640 |
| 3, 4, 6, 12 | split | 91,136 | 1.000 | 1.000 | 0.000 | 1.000 | 1.000 | 0.000 | 0.000 |
| 5, 7, 8 | one | 100,352 | 2.551 | 2.551 | 2.551 | 2.551 | 1.173 | 1.633 | 1.633 |
| 5, 7, 8 | split | 100,352 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 |

The split layout turns the flip into a simple per-PC loop. The other PCs have constant direction. The dedicated loop also made zero errors on all tested TⁿN and NⁿT streams across all lengths. P12 and raw had identical total error counts in each trial at periods 5, 7 and 8. On long alternating episodes at one PC (n ≥ 159), P12 made 27,648 errors over 14,336 episodes against raw's 14,336. P2 incurred the same loss. The extra information has saturated there.

The [serial implementation](sweep.cpp) uses the [E28 generator](../../e28/generate.py) at 64 rows and immediate training on the actual outcome after each prediction. Each arm has 4,096 logical direction bits and a separate 30-bit history. The two loop arms use the [512-bit E28 adjunct](../../compact/loop.hpp) with a 3,584-bit TAGE fallback. This adjunct overrides on confidence and observes the correct direction immediately. The RTL runs have different timing and loop controls. Count uses 22 literal outcomes and an 8-bit saturated current-run count minus one. Marker uses the P12 short-match marker and collapses the countdown on a complete match. No speculative fetch, recovery, cache or clock model is used here.

## What the history word alone can separate

Consider all fixed functions f(PC, word) returning one bit, with unrestricted storage. For each distinct key k in a stationary episode let T(k) and N(k) count the two answers. Either choice is wrong at least min(T(k), N(k)) times. Choosing each key's majority independently attains the sum of those minima. This proves the exact lookup optimum used in the tables. It does not bound a changing learner with additional information in its counters or loop table.

In this grid the optimum is **one mistake if n ≥ C+p, zero otherwise**. Raw and marker have C = 30. P2 has C = 157 if p divides 2 and 30 otherwise. P12 has C = 157 if p divides 12 and 30 otherwise. The fixed counter has C = 256 for p = 1 and 22 otherwise. [Independent enumeration](check.py) regenerates every tested key directly from the previous 256 outcomes, computes the optimum for both PC layouts, checks these thresholds and compares against the online encoders. The per-trial `best_*` columns count one episode. The summary scales them by 64.

For raw, P2, P12 and marker the threshold follows directly for these primitive words.

1. All four representations preserve at least the latest 29 outcomes. If the episode is at most 29 events, those bits determine the next answer. In a longer episode, a 29-event window contains at most one perturbation. At distinct phases two rotations of a primitive binary word differ in at least two positions per complete word because they have the same number of ones. The window contains at least two complete words for p ≤ 12. Even two perturbations cannot erase four differences, so a conflicting answer can only come from the same phase.
2. At a given phase, only the flipped event has the opposite label. Its last regular counterpart was p steps earlier. That counterpart has j = n−p intact preceding directions. Earlier counterparts have even fewer. When j < 29 the previous flip is still visible. With j ≥ 30, raw history repeats the final event's key. At j = 29 the 30th bit separates the two for raw. For a matching template the marker distinguishes this broken continuation from a complete one.
3. For an encoder comparing shift q in {2, 12}, a primitive p-pattern with p dividing q continues exactly through the intact run. At j ≥ 30 the previous perturbation breaks the comparison at j, so the stored length is min(j,157). Only when j ≥ 157 can the regular and flipped events share a key. Marker-only stops distinguishing at 30. When p does not divide q, the intact suffix fails the q-test once 22 bits are present. Otherwise p and q would imply a shorter period by the [Fine–Wilf condition](../theory/README.md), since p + q − gcd(p,q) ≤ 22 here. The same-phase conflict then follows raw history.
4. One conflicting final event contributes exactly one mistake. Its regular counterpart always has the same PC under either layout. The grid's fixed-counter thresholds are separately checked by enumeration.

## A learner failure below saturation

The [post-hoc probe](collision.cpp) inspects the final measured episode of TⁿN at the first frozen PC, 0x2000. Its [bank observations](collision.csv) illustrate why information recovery and learned accuracy differ.

- At n = 156, the P12 word after eight taken directions is 0x3ffffeff, and the exit sees 0x3fbfffff. Both give 0x103 under the longest bank's 14-bit XOR fold. They hit index 3, tag 42 with opposite correct answers. A shorter bank can still distinguish them. The learner predicts taken on both events and misses the exit despite an unambiguous full key.
- At n = 157, the exit's key is 0x3fffffff. Its folded value 3 maps to index 7, tag 38. The learner predicts the exit correctly.
- At n = 158, both the last continuation and exit use 0x3fffffff. Even a fixed lookup with unrestricted storage must miss at least one event.

## Reproduction

Run `./run.sh /tmp/new-diagnostic-directory` with a fresh path, C++17 and Python 3.10 or newer. The run uses one thread. The script compares all three output CSVs byte for byte, checks the direct oracle and replays 17 deterministic traces in the unmodified [E28 study](../../e28/study.cpp). These traces use the first PC and first word in each period and layout near 96 outcomes. All 51 TAGE observations for raw, P2 and count and all 17 raw loop observations matched.

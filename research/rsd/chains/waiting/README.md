# Redirecting a branch that is still unresolved

**No deadline passed.** Training only on unresolved branches yielded a peak net gain of 0.387% of recorded conditional wrong-path ticks on the corrected pilot. Every tested deadline lost ticks on the corrected reserved set. The [plan](PLAN.md) required one common deadline with at least 1% net gain, four positive categories and a 0.5 percentage point advantage over training on all outcomes in each set.

| Set | Deadline | Net ticks | Gain over all-outcome training | Positive categories | Net with smaller penalty |
|---|---:|---:|---:|---:|---:|
| Pilot | 16 | −7,821 | −45 | 2 | 4,867 |
| Pilot | 32 | 15,058 | 15,335 | 2 | 23,986 |
| Pilot | 64 | 8,946 | 12,298 | 3 | 24,114 |
| Reserved | 16 | −11,459 | −563 | 4 | 1,629 |
| Reserved | 32 | −8,170 | 1,236 | 4 | 6,198 |
| Reserved | 64 | −491 | 2,333 | 4 | 14,101 |

The denominators are 3,895,821 and 3,456,921 ticks. At 32 ticks, integer workloads supplied 14,524 of the 15,058 pilot gain. On reserved data, floating point lost 22,665 ticks. Even the smaller penalty left the learned rule below 1% in both sets. A hindsight choice of a constant action per key and window at 32 ticks gave 74,330 and 53,060 net ticks under the primary penalty. This uses future outcomes.

## Method and limits

The [replay](model.cc) runs separately at each deadline. It warms on 400,000 instructions and scores two million per window. Candidates execute strictly after the deadline measured from prediction. An unlimited table keyed by PC and original predicted direction starts at zero. Train on qualifying outcomes, adding one for an original mistake and subtracting one otherwise, saturating at ±7. Flip at +4 or higher. Only older branches executed strictly before the decision can train, in execution order with program order breaking ties. Controls train the same score on all outcomes, repeat the last qualifying error bit or flip every candidate.

Let L be prediction-to-execution time and d the deadline. An original mistake earns max(0, L − d − 4) ticks for a flip, allowing two ticks each for lookup and redirection. An originally correct prediction costs L + 4, or L − d + 4 in the smaller-penalty sensitivity. A false flip is charged even if execution falls within the four-tick delay. No cancellation is modeled. In the [results](results.csv), `wrong` counts flipped predictions originally wrong and `timely` counts those with positive credit.

The sums include overlapping intervals on the original stream. They omit changed training, history repair, wrong-path execution and arbitration with other redirects. Both sets had already appeared in earlier screens. This test gives no full-core performance estimate.

## Reproduction

Run `python3 -B check.py` here to verify the [aggregates](summary.csv) and [decision table](decisions.csv) against window counters and run metadata. To regenerate from timing files in a disposable copy, run `python3 -B check.py --write "$ROOT"`. This compiles C++17 and checks input hashes under `$ROOT/{pilot2,reserved2}/WINDOW/timing.bin`.

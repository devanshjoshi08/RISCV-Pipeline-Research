# Sparse child scoring under truncated target sampling

Freeze the first top-p, top-k and min-p test at 09:49 UTC before evaluating these modes. The accelerator lane studies greedy and full-vocabulary tree verification. I will separately test whether the **target** projection for impossible descendants can be bypassed before knowing the top-p denominator. [DICE](https://arxiv.org/pdf/2611.27891) already uses common Gumbels by logical output position. [MicroSpec](https://arxiv.org/pdf/2605.26444) targets draft vocabulary cost. Existing [interval selection](https://arxiv.org/pdf/2612.22215) and sorting-free sampling warrant deeper comparison. No novelty claim.

At node u the target has fixed, processed logits. Shared noise is fixed by output position and token, including the bonus token. Sampling keeps a prefix sorted by processed logit with smaller token ID breaking ties. A proposed child c cannot be reached if a scored sibling j ranks ahead of c in both the prefix order and the final perturbed order. If c was included, j must have been, and c loses. Thus only perturbed record highs along descending unperturbed score can survive. Any sampled non-child terminates traversal. Projecting the same small row subset for all parent states in one matrix multiply adds witnesses from *other* nodes and from the input context. These additional tokens can end a path without any of them being proposed at u. Keep the parent row for the full sampling step anyway. No prior distribution assumption on the proposals or their dependence on the noise is needed for this pathwise statement.

Compare sibling-only, whole tree token union, and union with context on the four immutable BF16 rounded-state panels in frontier/select. Include reference greedy and shared Gumbel controls. Predefine inverse temperature 1.25, nucleus p=.95, top-50 and min-p=.05. Use exact fixed scores and a separate conservative dot-product margin on independently recomputed scores. Count every retained node including a possible bonus, and charge the small prepass. Verify each reference greedy or sampled path is contained. Dynamic pruning is inappropriate for rejection-ratio or residual-distribution verifiers unless proved separately. Mask compaction and distributed communication cost remain open.

## Initial evidence

An [exhaustive test](check.txt) enumerates two to five options, three-valued scores and perturbations, every observed subset and all prefix lengths. On five options alone 390,515 of the 9,152,595 checks would lose the true observed winner by keeping only one perturbed option. The record test never loses the winner. This is a counterexample to the unconditional shortcut applied to truncated sampling.

The [screen](scan.cc) scored dense and sparse output rows by separate Accelerate FP32 GEMMs and fixed 16 stochastic draws per sampler and tree, plus greedy, on each of eight 16-tree panels. Full output score ranks determine the reference truncation and sampling path. The sparse interval comparison widens each scored logit for a pair of FP32 reductions using an L2 bound under normal range and ordinary FP32 arithmetic. All scored differences are asserted to fit. Both weight and hidden inputs were BF16 rounded. Near ties, biases, insufficient arithmetic precision and two-stage reductions can require retaining more nodes. [Independent numerical probe](../audit/TREE_RESULTS.md). The retained mask must include every reference row through the final token. A compact implementation can change reductions on remaining rows, requiring a stable kernel or recomputation on ambiguous margins. This is a coverage test. No speedup inference from row counts.

[Initial](results.txt) and [penultimate-layer](late.txt) panels have 4,160 trajectories each, eight short controlled contexts at two lengths. Draws and tree layouts are not independent prompts. All reference paths were covered. Draft quality changes the answer. Under nucleus sampling, late Qwen beam reaches 3.86 rows and needs 6.57/31 guarded rows vs 1.23 and 1.48 under the early draft. Late Smol beam reaches 2.63 rows and needs 5.66. Granting an exact small prepass, a competing policy guesses a single path by applying the same sampler to the shared subset alone. It retries from the revealed competing child whenever the actual token is a different child. This needs only 4.57 or 3.25 full rows, respectively, with one extra pass on one out of 256 trials each. Top-draft-first chains require 7.48 or 7.96 rows and 1.32 or 1.33 passes. A fixed one-pass schedule has a bounded latency advantage in principle, with a work disadvantage in these small batches. The total target and draft costs, not just the number of retained rows, determine utility.

### Reproduce

Stage the weights and prompt trees under [frontier/select](../frontier/select/). Run from the research directory on macOS with Apple Accelerate. The shell files verify tree hashes.

```sh
python3 -B canopy/check.py >canopy/check.txt
sh canopy/run.sh
python3 -B canopy/report.py >canopy/results.txt
sh canopy/late.sh
python3 -B canopy/late.py >canopy/late.txt
```

# Target projection over speculative trees

**Primary caveat.** A full target verifier processing only a draft chain and retrying on alternative matching children is faster than a whole-tree verifier with projection screening in seven of eight CPU cases. The head-only gains need a workload where broad trees are actually competitive, or a way to avoid extra projections during lazy target evaluation.

## Exact criterion

After the target backbone has processed a speculative tree, each internal node has a hidden vector, proposed child IDs and a final selection rule. Assume distinct children and a total order given by a deterministic per-token score, resolving ties to the smaller ID. Compute scores on any subset containing the children. Only the subset winner can be the selected child. If that winner is outside the children, none can be selected. Recursively retain reachable nodes and perform the full-vocabulary computation for all of them, including the final leaf's bonus query. Follow the actual target choices until the winner is absent. By subset monotonicity, no consumed node could have been removed. Pooled candidates use all proposed tokens in the tree, optionally with every token in the visible prefix. A candidate with an out-of-tree ID can establish that no proposed token is possible, without certifying the actual winner.

Applicable to greedy and the same full-vocabulary Gumbel draw per request, depth and token. The fixed sampled benchmark uses deterministic SplitMix64-derived noise converted to FP32 and added in FP32. This does not authorize substituting an arbitrary fixed ordering for rejection sampling with proposal ratios, or for top-k/p truncation. Logit processors must be applied identically and independently of unavailable vocabulary information. Relevant work includes [DICE](https://arxiv.org/abs/2611.27891), [MicroSpec](https://arxiv.org/abs/2605.26444) and [SpecVocab](https://theyoungkwon.github.io/papers/articles/williams_specvocab_2026.pdf). The last optimizes draft vocabulary. No claim of established novelty.

Differences in FP accumulation can flip the answer. With ordinary FP32 dot arithmetic on finite normal-range BF16 inputs, the sum of absolute products is bounded by the two norms. A conservative bound on the difference between a compact and full dot uses 2.001 γ(D+6) times hidden norm times maximum row norm, plus 1e−5 slack for the finite noise addition. The benchmark expands to all children within twice that bound of the subset maximum. If any compact projection winner is similarly close to another token, recompute each potentially winning vocabulary tile at the exact dense batch shape. Determinism, exact operands and ordinary FP32 accumulation are required. Independent `../../audit/out_tree.cc` found many small dot differences and explicit near-tie witnesses. Compact equal scores are unsafe to assume.

## Generation and replay

Prepare the models and hidden-state references as in [findings.md](findings.md). Use a separate directory for reruns. Existing hashes are for this Apple host.

```sh
sh run_tree.sh
python3 late.py
shasum -a 256 -c trees.sha256
shasum -a 256 -c late.sha256
sh paths.sh
python3 pathview.py
sh body.sh 2
python3 bodyview.py
sh speed.sh
python3 speedview.py
sh chase.sh
python3 chaseview.py
```

`tree.cc` generates 16 trees per shape and model at prefix lengths 12 and 24 for eight synthetic contexts. The binary tree uses two proposals per parent at depth 5, totaling 63 nodes. Beam width by depth is 1,4,6,6,6,4,2,2 for 31 nodes, ordered by cumulative draft log-probability. Draft states stop five target layers early, or one early for latebeam/latebinary. Target completions attend only to true ancestors. This is a controlled, expensive draft with fixed proposal trees, not a deployed self-speculation implementation. Headers in `cache/{smol,qwen}.*.tree` are four little-endian int32s for request count, nodes, hidden dimension and vocabulary. Each request stores int32 prompt id, length, then nodes in parent-first order with int32 parent (−1 at root), token and D FP32 postnorm entries rounded to BF16.

`paths.cc` and generated headers in `body_headers.py`, `speed_headers.py` implement 0 dense, 1 sibling probes, 2 pooled proposed tokens, 3 first-ranked draft chain plus replay on any alternate matching child, 4 pooled plus first 128 vocabulary tokens, 5 pooled plus prompt prefix, 6 same with fixed maximum-depth+1 slots per request and dense overflow, 7 serial active-only dot probes. All use single-worker Accelerate SGEMM and NEON max selection. `paths.csv` uses adjacent request IDs. Later `body`, `speed` and `chase` reorder requests so B4 consists of four different contexts of the same length. Results with a q prefix are Qwen. All CPU wall times are microseconds.

- `speed` is head only, measuring gathering, candidate probes, compact projection, winner selection, ambiguity replay and traversal. Greedy chunk sizes 256/1024/4096/16384/full, randomized mode order. Best aggregate per-method time ratio of dense to pooled prefix, B1/B4. Smol beam 1.209/2.414, binary 1.756/3.877. Qwen beam 1.117/2.291, binary 1.666/3.870. Compared with first-chain head replay, 1.238–1.887. Fixed padding can lose, e.g. Qwen sampled beam B1 0.945 against dense at chunk 1024. One timing per prompt and configuration, shared machine.
- `body` includes every target layer over a fixed prefilled KV prefix, then 1024-wide head chunks. Modes 0 and 5 alternate twice. All late shapes reproduce archived states and target outputs exactly. Actual target verification ratios 1.048–1.209. The common layer body alone varies from 0.969 to 1.075 between arms. Holding it at the mean of each pair gives 1.033–1.190. The B4 cohorts have only two independent groups. No drafting, serving, concurrent load isolation or end-to-end generation claim.
- `chase` adds mode 8, processing the first draft chain through *all* layers. On an alternate valid child, append a new chain at that child, retaining prior KV. Both decisions and later layer dispatch use completed earlier predictions. Chain-retry/context time ratios Smol beam 0.907/0.490 B1/B4, binary 0.593/0.308. Qwen beam 1.057/0.760, binary 0.689/0.330. No emitted differences, though 0–3 BF16 entries differed per 16 requests as shapes changed. The control cannot guarantee bitwise agreement with dense under arbitrary inputs. Stopping at the first non-primary edge yields fewer tokens and can further improve apparent time per emitted token, but alters future request shapes. Single-run comparisons do not isolate thermal or frequency noise.

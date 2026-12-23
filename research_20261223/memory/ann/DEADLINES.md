# Scheduling exact prefix scoring in graph search

This is a cold-traffic relaxation of a specified graph search. All bounds depend on its information and execution model. The physical records have structure that a different algorithm could exploit.

## Information contract

From a known scored entrance, expand the least total key among discovered, unexpanded vertices while it lies within the best ef discovered keys. Each key is the pair (squared distance, stable ID). Each expansion reveals an adjacency list, and unseen targets are discovered once. Require the same ordered expanded IDs and scores and the final best ef with scores. The graph and distances are fixed. Redundant reads need no new work. The entrance, upper graph, adjacency, queue operations and all other costs are free.

Each discovered target v starts with lower key L₀=(0,v). Its ordered blocks reveal L₁, …, Lₛ, nondecreasing, with Lₛ the exact key. Reading later blocks early is permitted. No information is revealed until all blocks through the corresponding position arrive. In the opaque prefix model, after every proper prefix the remaining exact score can still equal the lower score or rise arbitrarily, independently of other vertices. The algorithm must work for every such completion. This omits geometry, upper bounds, independent interpretation of a later block and further evidence in earlier raw bytes. Only the specified key update rule is considered on the physical data.

Let expansion keys be x₀, …, xₘ₋₁. Let xₘ be the final ef-th key, or infinity if fewer exist. A vertex first discovered by expansion j can issue its first read after that expansion. For prefix block k (one-based) define

    r(v,k) = j
    d(v,k) = min { b | j < b ≤ m and L_{k−1}(v) ≤ x_b }.

An empty set means no compulsory job. Deadlines along a row never decrease and compulsory jobs form a prefix. Every physical address in our fixed rank-zero paths is known from v alone at discovery.

## Why the deadline is necessary

Before expansion b<m, an unevaluated vertex with lower key no greater than x_b could have to expand first. In the real run, a vertex whose expansion was earlier than b had a deadline no later than its own expansion. Thus take the first such b. If block k is still absent, the revealed prefix is no longer than k−1. Complete its opaque score to L_{k−1}, changing no other vertex. Either the required transcript diverges earlier, or the alternative vertex precedes x_b. If v is itself the expansion, its exact score must be reported and a raised score changes that report. Equal keys require equal IDs. At b=m the same argument inserts v into the final ef, or changes a score already required in the transcript. The final cutoff never exceeds an earlier cutoff.

Conversely, presenting just the jobs by those deadlines leaves all unscored lower keys strictly above x_b at step b. Any point that should be expanded then has all its blocks. Its rank within the ef is therefore known, and at the final boundary no unresolved vertex could change the result. An ordinary lazy minimum-queue implementation refining one block at a time recovers these jobs without clairvoyance in the serial case. Until it reaches the next expansion its current minimum lower key cannot exceed that expansion's key. At the end the same statement holds with the final cutoff. This is also the suffix maximum test from [the single-bound proof](../../boundsearch/PROOF.md) applied at each prefix. The connection to established minimum under uncertainty is discussed in [Lemma 2.3](https://arxiv.org/pdf/2305.09245#page=5).

## Cold round relaxation

Each candidate block consumes one unit-latency service slot and K slots are available per round. A round ends before the next round begins. Control moves between expansions at zero cost. No row-capacity limit applies. A clairvoyant scheduler can choose exactly the compulsory jobs, including later blocks before prior scores, as soon as the corresponding ID is known. This is a lower bound for the opaque contract. It gives no plan for predicting which optional reads to issue on real hardware.

Let F_b be the completion boundary before expansion b, with F₀=0, and Fₘ before termination. If N(a,b) counts jobs released at or after a and due at or before b, every feasible execution satisfies

    F_b ≥ max_{0 ≤ a < b} (F_a + ceil(N(a,b)/K)).

The recurrence with equality is sufficient in this relaxation. It fixes stage capacities K(F_{j+1}−F_j). A job can choose any slot in stages r through d−1. In any subset of jobs the union of these stage ranges separates into intervals. The number of jobs per interval is at most the interval capacity by the recurrence. Hall's condition holds even if some stages have zero capacity. Equivalently, earliest deadline first has a feasible schedule by exchange. The code constructs this witness and checks every deadline. This interval argument uses established scheduling facts. Scientific value depends on usefulness to architecture and comparison with practical controls.

Two weaker diagnostics are ceil(total jobs/K) and the sum over j of ceil(N(j,j+1)/K). For immediate within-parent pruning, replace each later threshold by the ef-th exact discovered key just after the current expansion, assign that parent as release and the next boundary as deadline. These are optimistic because read choices exploit hindsight. The all-row reference consumes every block within the discovery stage.

For a second relaxation allow only one block per row per round, so a successor needs the previous score. Add max_v N_v(a,b) to the maximum of volume constraints in the sense that each interval must satisfy both bounds (take their maximum). This refinement is necessary. No sufficiency is claimed. A row-head earliest-deadline heuristic and fully causal controls are measured separately.

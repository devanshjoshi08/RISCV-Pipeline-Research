# Does branch prediction change what the load scheduler learns?

Research notes · 20 December 2026 · [Pilot](../preliminary/README.md) · [Methods](../preliminary/Methods.md)

**Test the timing of one learned dependence.** In the pilot, both gshare histories eventually set the same three memory dependence table (MDT) bits. Six bits set entry 455 four calls earlier and finished 96,106 cycles later. Six bits won under every fixed preset. Freezing the whole table changes several decisions at once. The open question is whether moving just one transition reverses the cycle ranking and which dynamic branch decisions move that transition.

## Novelty matrix

| Primary evidence | Established result | What this study must demonstrate |
|---|---|---|
| [Fu et al., 2026, §§7–8](https://www.mdpi.com/2076-3417/16/16/8112) | In RISC-V gem5 O3, the lowest branch miss rate can lose on throughput. The authors measure aggregate penalties. | Identify a causal path from branch decisions through memory prediction to later cycles. Measure retired conditional misses separately from backend recoveries. |
| [Godala et al., Correct Wrong Path, 2025](https://webs.um.es/aros/papers/pdfs/brgodala-cal25.pdf) | Wrong-path execution changes both instruction and data cache behavior. | Check cache timing as an alternative cause and as a possible step before the first violation. |
| [Kim and Ros, PHAST, HPCA 2024, §IV.A.1](https://webs.um.es/aros/papers/pdfs/sskim-hpca24.pdf#page=6) | Early updates can learn spurious dependencies. With lazy squash, most predictors studied preferred early updates, PHAST favored commit, and NoSQ barely changed. | Classify the triggering event. A legitimate conflict between correct-path instructions can also become visible only under one schedule. |
| [Chrysos and Emer, Store Sets, ISCA 1998, pp. 9–10](https://people.csail.mit.edu/emer/media/papers/1990s/1998/1998.06.isca.storesets.pdf#page=9) and [XiangShan Nanhu design](https://docs.xiangshan.cc/projects/design/zh-cn/nanhu/memory/mdp/mdp/) | Store Sets evaluated cyclic clearing and two-bit counters. Nanhu tracks several stores per set and supports configurable invalidation. | Show that the effect survives forgetting and more selective waiting. |
| [Mose et al., MASCOT, HPCA 2025, §IV.C–D](https://www.cl.cam.ac.uk/~tmj32/papers/docs/mose25-hpca.pdf#page=6) | The predictor records independent cases explicitly and ages entries under allocation pressure. | Compare against learning from negative evidence when addresses are available. |
| [Panayi et al., PG-MDP, 2026 preprint](https://arxiv.org/abs/2604.08445) | Profiled independent loads can bypass prediction and training while keeping ordering recovery. | For selective bypass, include a filter trained on separate inputs and report the extra violations. |

This targeted search found no direct demonstration of a branch predictor ranking reversal caused by moving one memory predictor update. Priority remains open. PHAST is the closest overlap on spurious training.

## Tests that could overturn the explanation

1. **Move only entry 455.** Cross both histories with early and late activation at matched retired-instruction counts from the original runs. Suppress other writes to 455 while letting every other entry learn. Verify when the new value reaches rename. Reproduce the native schedules first, then exchange them and run an unused-index control. Report all four cycle totals. If the ranking persists under matched activation or exchanging activation barely changes cycles, narrow the single-entry claim.
2. **Find the trigger.** Log the dynamic store, all matching loads, addresses, byte ranges, selected PC, issue times, accepted write and first bit change. In [RSD’s load queue](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/LoadStoreUnit/LoadQueue.sv), a same-cycle match can replace a queued match. [Accepted training survives flushes](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/Scheduler/MemoryDependencyPredictor.sv#L25-L36). Separate an older redirect killing the pair from an order violation replaying its own load. Check all PCs sharing the index. Override candidate branch predictions one at a time before the event and test whether the relative issue order changes.
3. **Challenge generality.** Repeat on unseen inputs, different code layouts and a second workload with intermittent dependencies. Count otherwise ready loads held by the MDT, replays and end-to-end cycles. Overlapping waits cannot be added as lost cycles. Check retired instructions, registers and output memory. Repeated calls sharing state form one trajectory.

## Baselines and design decision

Start with stock RSD, always speculate with recovery active, always wait, and a tuned periodic clear. Compare cycle-based clearing with a fixed number of retired memory operations so changing speculation cannot silently change the refresh schedule. Add a full-PC diagnostic to remove aliasing, finite Store Sets with clearing, and a compact multi-history branch predictor. Report bits, ports and lookup latency separately. Tune on disjoint inputs.

**Choose the mechanism after tracing.** If older redirects kill the training pair, test tentative protection for retries and cancel persistent learning on that older squash. Compare with immediate and deferred training. If correct-path conflicts are rare, test short-lived protection after the first violation and extend it only after a distinct recurrence following expiry. Keep ordering checks and replay active. Enforced waits hide potential violations, so an uneventful protected interval gives weak evidence of independence.

If ordinary clearing or Store Sets removes the slowdown, scope the result to persistent load-wait tables. A new controller earns a performance claim only by beating those baselines on held-out runtime with its costs included.

## Follow-up on multi-instruction fetch

RSD's [fetch logic](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/Pipeline/FetchStage/FetchStage.sv#L132-L146) can discard a second lane while still marking it eligible for history. Its [gshare logic](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/FetchUnit/Gshare.sv) breaks on a taken conditional history update. [Decode](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/Decoder/DecodedBranchResolver.sv#L140-L218) resolves multiple distinct cases, including direct jumps and predicted returns.

[BOOM v4 global history update](https://github.com/riscv-boom/riscv-boom/blob/master/src/main/scala/v4/ifu/frontend.scala#L62-L95) masks branches by the control-flow position. Its [fetch target queue](https://github.com/riscv-boom/riscv-boom/blob/master/src/main/scala/v4/ifu/fetch-target-queue.scala#L139-L160) also intersects branch masks with valid slots. These are direct precedents for treating lane masking as ordinary baseline hygiene. BOOM has different history encoding. Neither these sources nor our measured change establishes a novel algorithm. Compare history semantics and update costs explicitly in future controls.

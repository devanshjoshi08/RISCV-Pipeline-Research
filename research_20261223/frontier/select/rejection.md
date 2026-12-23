# Successive-sampling target projection

Real BF16 MPP output projections and CPU double residual sampling on the [audit fixtures](../../audit/REJECT_RESULTS.md). See [audit algebra](../../audit/REJECT_PROTOCOL.md), [parent feasibility proof](../../envelope/PLAN.md), and [Metal controls](metal.md). This is a hybrid head benchmark. Cache weights, draft distributions and hidden states before timing. Check every draft logit digest and sampled child. Charge actual dependent projection waves, transfers through shared memory and normalized decisions, including residual and leaf bonus. No target layers, drafting, external service or full proposal-storage cost. M5 host under concurrent work. Eight synthetic prompts at lengths 12/24 and repeated draws from the same fixed proposed trees. Full FP32 CPU and native MPP BF16 dot products are different references.

```sh
sh reject.sh 4 16 32
python3 rejectview.py
sh spare.sh 8 16 32
python3 spareview.py
sh residual.sh
python3 viable.py
python3 book.py
python3 packview.py
sh ceiling.sh 8 16 32
python3 ceilingview.py
```

- `reject.mm` measures late-exit trees. Modes 0 dense, 1 primary-chain projection and retry on later matching children, 2 observe all proposed and prompt IDs before one compact projection, 3 use the first feasible chain from the same observations and retry as needed. At a node with unnormalized draft q, set a lower bound on the initial target normalizer using observed unique token masses. The first proposal can only accept if its target/draft ratio exceeds this lower mass times the acceptance uniform divided by initial total q. Each later proposal requires a ratio at least the maximum of lower mass divided by total q, first ratio divided by first uniform, and prior ratios. The score stage uses actual target cells from a small MPP matrix. Conservative 1e−9 relative slack is an empirical numerical buffer. No libm guarantee. Draws 0–3 matched the CPU reference. At B4 mode 1 / mode 2 wall ratios 1.124/1.198 for Smol width 2/4, 1.095/1.191 Qwen.
- `spare.py` adds blind controls for draws 4–11. Mode 4 fills 32 slots in priority order by depth plus 16 times sum of sibling indices. Mode 5 uses 64 slots. Mode 7 prioritizes a heuristic likelihood based only on verification uniforms. Each retries if a needed node is missing. Mode 6 uses mode 4 after the same screen as mode 2. Best blind to mode 2 on Smol width 2/4, B1 0.860/0.852, B4 1.019/0.999. Qwen B1 0.966/0.987 and B4 1.065/1.082. All GPU policies matched. One Smol width4 draw gave a different terminal token from CPU. `residual.csv` reproduces it with full GPU target. Max logit shift 1.91e−5 changed the residual CDF through ID9095 from 0.396800571 to 0.396800163 around u=0.396800432. GPU token 9098, CPU token 9095.
- `viable.py` exports private mask bits from the parent implementation, checking each count against all 12,288 archived rows. `book.py` verifies each guarded mask retains every consumed node. It packs distinct prompts by equal prefix length in B1/B4/B8. `cut` restricts candidate tree before verification using the same ordinal rank policy. Stopping at the first unexpanded child still emits the selected token. This changes future rounds. `blind` and `rcond` / `rjoint` use available slots and pay for additional waves rather than shortening the verified prefix. At B4 with a 32-node total tree budget, the blind cut preserves 85.4/82.6% of emitted tokens at width 2/4 on late panels. Dense, conditional and stronger joint masks all consume one 32-row projection tile. At 64 nodes the blind cut preserves 94.9/92.6%, rich conditional and joint still consume one tile. Rich includes 32 high draft tokens per parent.
- `ceiling.py` grants these stronger decisions zero cost in a timing test. B4 draws 4–11. Modes 8/9 conditional/joint with context, 10/11 with rich observations. Mode 12 gets true consumed nodes free. Modes 13–16 repeat 8–11 with 32-slot priority filling plus retries. Mode 4/5/7 are blind as before. Context conditional/joint wall ratios Smol 1.034/1.023, Qwen 1.015/0.992. Rich 1.019/1.032 and 1.005/1.007. With the 32-slot cap, rich conditional and joint issue exactly one 32-row tile for every measured batch, matching hindsight. Best blind to rich joint wall 1.093/1.086 and 1.120/1.142. This does not establish a practical advantage for stronger feasibility over capped conditional selection.

## Feasibility ceiling incorporating the independent scalar-completion test

```sh
python3 viable.py
python3 book.py
python3 packview.py
sh ceiling.sh 8 16 32
python3 ceilingview.py
```

`viable.py` derives an instrumented private copy of [the independently implemented test](../../envelope/test.cc). Mode identities and arithmetic are unchanged. It emits conditional and joint masks and checks them against all 12,288 independent rows. `book.py` verifies all actual selected nodes survive, analyzes cohorts of 1/4/8 distinct prompts and compares full verification, feasibility, blind retries, and reduced trees with capacities of 16/32/64/128 total nodes. Late B4 padded to 32 physical rows costs 5,760→4,640 context-only width two and 5,920→4,320 width four. Rich costs 4,576→4,096 and 4,512→4,096. Capping the tree before verification at 64 total nodes allows conditional and joint rich filters to fit in one tile. The cap also drops about 5.1%/7.4% of emitted tokens at widths 2/4.

`ceiling.py` times an intentionally optimistic case. CPU masks are supplied free, the measured GPU runs the requested projections, and the CPU runs the full normalized decision at each actual visited node. Unobserved conditional and scalar root costs remain omitted. Modes 8/9 context conditional/joint, 10/11 rich, 12 true consumed rows, 13/14 context cap32 with retries, 15/16 rich cap32. B4 held-out draws 4–11. Context conditional/joint wall ratios 1.034/1.023 for Smol widths 2/4 and 1.015/0.992 Qwen. Rich ratios 1.019/1.032 and 1.005/1.007. With a 32-slot occupancy-aware cap and replay, rich conditional and joint both issue one 32-row tile on every measured batch. Best blind-to-joint rich wall 1.093/1.086 and 1.120/1.142. Numerical caveat above recurs for the same Smol residual fallback. No distinct practical case for the stronger scalar test on this host so far.

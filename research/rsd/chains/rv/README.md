# Late branch comparisons on SoomRV

**Stop the proposed arithmetic pre-execution test.** Just 632 retiring misses across 50,937,474 instructions had a repeated, ready arithmetic slice with enough lead over both ordinary execution and a comparator using the original results. Only tlsf, aha-compress and levenshtein reached 0.25 qualifying misses per thousand instructions. After removing tlsf, the largest contributor, the rate was 0.00876 per thousand. The [plan](PLAN.md) required six programs across two cohorts and a remaining rate of at least 0.10.

## What delayed the branch?

[Aggregate counts](summary.csv) and [program counts](programs.csv) join all 68 existing matched RV32IM timing files to the same retirement streams. The 9,367,841 conditionals include 251,258 direction mistakes. A late branch takes at least eight observed ticks from rename to executable comparison. Among 131,917 late mistakes, just 117 have both source results by rename on the observer's bus convention. The two rename-ready flags agree that both inputs were ready in 114 cases. The flags can signal availability separately from physical values.

| Filter on late mistakes | Cases remaining |
|---|---:|
| No direct load operand at any distance | 57,749 |
| A direct arithmetic result arrives after branch rename | 55,580 |
| Bounded graph repeats twice and needs at most three external register values | 35,357 |
| All external values already present at rename | 1,212 |
| At least two ticks before normal EX | 1,212 |
| Also at least two ticks before a comparator using normal producer results | 632 |
| Also no external value overwritten in the architectural map | 36 |

The last line is a diagnostic. Replaying 596 of the 632 needs at least one older register version. The trace knows which value, whereas hardware would have to keep its physical identity and lifetime. Of the 632, 533 include multiple arithmetic operations. Dropping the repeat requirement, keeping all other primary tests, gives only 964. Moving the late threshold to six or twelve ticks gives 1,244 or five qualifying cases respectively. Allowing external values to arrive late on their actual schedules gives 2,063. Also granting foresight at the oldest included producer's rename gives 2,638.

Of the 1,928,938 accumulated rename-to-EX ticks for late errors, 1,821,118 elapse by the last observed source result. This sum counts overlapping branches repeatedly. The remaining time is split using an optimistic issue pipeline floor. Write R for observed rename, E for branch execution, W for each source's registered result time (rename for encoded immediate tags, zero for x0), and W* for the latest. The floor is the latest of R+3 and both source W ticks with one added for a direct load. Normal [queue insertion, selection and registered issue](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/IssueQueue.sv#L255-L342) precede [operand delivery](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/Load.sv#L103-L185). ALU forwarding may precede registered writeback. A load bus result can coincide with registered issue one tick before EX. See the [RTL timing review](../../horizon/bypass/FEASIBILITY.md).

The three nonnegative pieces are max(R,W*)−R, floor−max(R,W*) and E−floor. They sum to 1,821,118, 70,547 and 37,273 ticks. The residual is at most one tick on 124,208 late misses and at least three on 4,962. This measures the timing left after an optimistic pipeline minimum. Without per-cycle queue admission, port competition, early forwarding and selection state, attributing it entirely to queue contention would be unjustified.

## What the graph test assumes

[Study code](study.cc) walks both operands back through register definitions on the retiring path. It picks the newest reachable eligible writer first, up to four in the last 32 instructions. External operands are distinct nonzero register versions. The graph keeps producer PCs, input roles, shared edges, and external writer PCs and register names. It verifies fixed words per PC, re-evaluates every simple arithmetic result, and checks each branch's direction from its actual operands. For each static branch, the two most recent shapes retired strictly before rename must agree with each other and with this instance. This grants unlimited per-PC storage. Two matching nonempty shapes with at most three external values appeared before 5,092,649 conditional instances. The next shape matched 4,494,974 times, before any other filters. Shape repetition by itself is insufficient for live value binding.

One tick is charged for dispatch, one per dependent arithmetic layer with unlimited parallel units, and one for comparison. External values arriving later are allowed immediate forwarding in the relaxed sensitivity. Normal-comparator time is max(R,W*)+1. The primary screen requires completion at least two ticks before both that comparator and EX. A candidate directly consuming a load is always excluded, including those outside the [earlier bypass](../../horizon/bypass/README.md) distance cutoff. All figures are tied to an unchanged trajectory, with no recovery arbitration, speculative effects, physical fanout, register capture or implementation timing measured.

## Exploratory load timing

[Follow-up](FOLLOWUP.md) and [results](indirect.csv) examine external dependencies after the primary failure. Among the 35,357 repeated late slices, 32,868 require a later load result indirectly. Quadsort contributes 13,828. Only 13,004 have exactly one delayed external value and that value from a load. In this subset the base writer was ready by branch rename on 2,992 cases and the registered address was present on 297. Only 449 spent at least four ticks between the registered address and the result bus. That interval includes scheduling and forwarding as well as any cache delay.

Allowing the exact observed data times gives 1,180 cases meeting the two lead tests in this subset. Giving a free extra address generator at branch rename, while holding observed AGU-to-WB latency fixed, gives 4,556. Fannkuch alone contributes 2,494 of the 3,376 increase. Starting address work at the load's own rename with perfect foresight gives 5,220. Supplying the exact result at branch rename gives 12,998. These counterfactuals cannot establish that early memory issue is safe or that timing would persist. They leave store ordering, cache contention, faults, data speculation and changed-path timing unresolved.

## Verification

From this directory run `python3 -B check.py`. The offline check recomputes the gate and sweeps from [compact miss evidence](evidence.json.xz), checks retiring miss order against [archived logs](../../horizon/load/captures.tar.xz), matches all 108,382 earlier direct-load events by ordinal, PC and timing, and reconstructs the single-load timing sensitivities. Each compressed program record contains the original timing file SHA-256, ten counters in the order written by study.cc, and the per-miss fields listed in [collect.py](collect.py), relative to branch or load rename. Earlier bus times saturate at rename where only readiness matters. The graph itself requires the original traces. [First-pass hashes](first.sha256) cover the exact 22 original per-miss fields, including ordinals and absolute times, prior to the follow-up.

To rerun the reconstruction use a little-endian host with C++17, Python 3 and the five existing directories in this order. No RTL run is required. The timing binary layout is defined by [probe.hpp](../../horizon/timeliness/probe.hpp) and [capture instructions](../../horizon/README.md). The collector compiles in external scratch, compares the original logs and trace digests, verifies the first-pass rows and checks all new results against the archive. The `--write` option regenerates the corresponding evidence or CSVs in a disposable copy.

```sh
z=/tmp/epoch-tc.nsR7uhRo
cross=/tmp/tc-cross.yYVNyBxk
python3 -B collect.py "$cross/bypass" "$z/batch" "$z/newapps/batch" "$z/finalapps/batch" "$cross/apps/batch"
python3 -B check.py
```

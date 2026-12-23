# Speculative store packing, local screen

This is a research candidate under challenge. No publication, implementation priority, or hardware performance claim. [Frozen corpus and commands](findings.md), [version hashes](basic.sha256).

## Principle

A physical entry holds bytes for up to K consecutive logical stores into one aligned power-of-two region. Each store covers a contiguous naturally aligned power-of-two interval. Intervals are pairwise disjoint. Exclude atomics, fences, MMIO, coherence anomalies, faults, and other unmodeled operations in any actual implementation. No merging of overlapping data. Every store reserves its own row at rename and acquires an age. A later merge after address and data readiness retains separate visibility, forwarding and undo. A speculative address prediction is unnecessary.

Use one common region tag, an ordinary validity mask, the youngest logical store sequence number, and a small descriptor. For a matched load, ordinary forwarding across rows compares ages. For a load later than every member, take the entire matching mask. For loads between logical members, include only bytes whose producer precedes the load. For retirement or a squash decode the current row, delete a prefix or suffix, and re-encode any survivors. Store payload data must remain reachable if a younger logical store that currently names a shared row is squashed. The timing model assumes that the shared physical slot can be rebound and each surviving age found. It does not implement the mapping, branch cleanup, forwarding ports or writeback arbitration.

## Exact mask observation

The smallest dyadic interval containing all valid bytes is identified by the highest differing bit of the first and last valid byte positions. If two or more disjoint dyadic blocks are present, none can cross that midpoint. A dyadic block that did would contain the whole interval, contradicting disjointness. Thus the midpoint partitions the union into two nonempty sub-unions. Recursing until one store remains gives a full ordered binary tree. A descriptor can specify tree shape and the temporal permutation of the leaves. No explicit cut position or per-byte age is needed. For a pair, split the mask at that bit and one order bit distinguishes which was earlier. One more bit distinguishes the pair from an ordinary record.

For K maximum pieces, the local alphabet size sufficient for arbitrary order is the sum from k=1 through K of Catalan(k−1) × k!. If the region holds at least 2^(K−1) bytes this bound is attained for a full mask. Recursively split a whole interval at the midpoint for each internal node of any shape. Every such partition supports every order. With data, mask, region tag and youngest age fixed, the separate logical state must distinguish them, assuming no other side information. For K=2, 3, 4 this gives 3, 15 and 135 states or 2, 4 and 8 bits. Enforcing monotone address order gives at most 17 states for K=4. These are local coding bounds only. Ordered [dyadic partitions and Catalan counts](https://www.esaim-ps.org/articles/ps/pdf/2011/01/ps0832.pdf) are classical. See [older speculative merging](https://patents.google.com/patent/US7849290B2/en), [disjoint mask merging with a program-order FIFO](https://patents.justia.com/patent/20120117323), [retired-store coalescing](https://patents.google.com/patent/US20240037036A1/en). The question is whether the representation reduces realistic associative pressure over simpler alternatives.

mask.cc checks every natural dyadic pair through 64 bytes and every contiguous load interval, including removal of either piece. fragments.cc checks the descriptor for all ordered disjoint partitions up to K=4 at 8 and 16 bytes, and 10,000 sampled cases per K and size at 32 and 64 bytes. Every nonempty surviving contiguous subsequence is re-encoded and checked. Dynamic `VERIFY_PACK=1` checks the descriptor for each selected join. This verifies a mathematical observation, not an entire memory implementation.

## Chronological policy

Baseline memory timing, queue conventions and shifted controls appear in [the write screen](findings.md). Older `pairs.csv` and `dyads.csv` give program-order placements, which can grant a row already required by an earlier-finishing neighbor. Use `chronology.csv` and `packs.csv` instead. Eligible boundaries between consecutive stores are offered at the later completion, on the correct path only. Stores reading memory in the same macro are excluded from eligibility. One join starts each cycle, breaking ties in age order. A job can join existing groups if disjoint, within K, not busy and the oldest member has not yet drained. In retry4 an otherwise eligible boundary blocked by merge occupancy may retry up to four cycles. The physical token of the left group is released after a two-cycle transfer, or at its original last store's drain if sooner. Logical stores keep unchanged in-order publication times and a separate age cap of 96 at 64 physical slots. The capacity scheduler processes pending jobs in chronological order before admission, including any that could release a slot before the apparent earliest free time. Already committed membership may not be retained by a separate architectural mechanism without proof.

At 64 physical slots and 32B, K4/retry4, model time saved on 14 first / 12 additional intervals is 2.13% / 1.07% mean, 1.08% / 0.47% median. Ordered-only saves 2.13/1.06%, uniform 8B only 1.96/0.80%, postcommit 1.40/0.34%, and without retries 1.86/0.77%. Additional 8, 16 and 32 conventional entries save 0.82/0.50%, 1.58/0.97%, and 2.29/1.33%. VPR first phase dominates mean gains. The detector's advantage over simple aligned equal-width packing is small. These percentages use nominal 32B rows even for wider transfers, challenged below.

## Sensitivities

```sh
make sensitivity surface narrow
EXE=./surface WARM=600000 python3 run.py prefix phase2 > surface.csv
MERGE_LAT=4 EXE=./sensitivity WARM=600000 python3 run.py prefix phase2 > limits.csv
python3 limitview.py limits.csv
EXE=./narrow WARM=600000 python3 run.py prefix phase2 > narrow.csv
python3 narrowview.py
```

Using 16 age-assigned RFO slots and four-cycle joins still gives 2.05/1.03% vs +16 ordinary entries 1.57/0.97%. With only eight slots the benefit falls to 1.78/1.03%. Just 20,816 of 3,366,673 stores are wider than 16B. The proper challenge is narrower ordinary rows at equal cost and physical mapping of logical store sequence numbers, rather than an unconstrained wide queue. The raw structural scan surface.csv counts every possible matching adjacent interval. It does not show how many loads encounter a speculative packet in time.

## Counterexample and decision

```sh
EQUAL=1 EXE=./narrow WARM=600000 python3 run.py prefix phase2 > equal.csv
python3 equalview.py
```

Narrow reserves ceil(decoded width / row width) physical chunks at rename, assigning two physical drains per cycle and retaining all pieces until the last one drains. One logical age per store. Unaligned chunks are not further split at boundaries. 16 isolated RFO slots, four-cycle transfers, up to four retry cycles, 96 logical ages for 64-entry cases. A 64×16 K2 policy gives 1.69%/0.69% mean cycle reduction, ordinary 72×16 gives 0.80/0.48%, 80×16 gives 1.58/0.99%, 96×8 gives **2.10/1.23%** at comparable nominal bytes. An opposite-halves-only pair already gives 1.62/0.59%. The [independent review](../../audit/store_score.csv) separately challenges the larger design with a narrower array and reproduces active merges.

Hardware costs remain open. A rough nominal comparison of 64×16 with two-bit extra descriptor and 96×8 without descriptor might assume 48 address bits, one validity bit per byte, 24 other bits in each, 128 or 64 payload bits. This gives 13,952 vs 13,824 bits, excluding porting, remapping, queue indices, age lookups, CAM logic and conflict handling. A 96→64 logical-to-physical map would add 576 bits to the former even before a free list. Fewer comparators alone require strong alternative [indexed forwarding](../../memory/checkpoint.md). No equal-area or energy advantage is established.

The 32B timeline records 1,017,509 joins, 997,390 before retirement of their youngest member. Loads in the program interval between members and issuing in the modeled live window after transfer share the region on 334 occasions and overlap a younger store's bytes on one. At 16B the corresponding counts are both zero in this panel. These statistics rely on optimistic issue timing and do not justify ignoring rare forwarding or rollback cases. A conservative ban on any intervening load still yields 1.45/0.56% at 16B. A rigorous design must address address-space tags, branch rollback of a partial group, exceptions, TSO ordering, data-copy ports, and retained ages during transfer. Any unrepresented later disqualifying operation between two stores must cancel the join. Demote as a standalone performance contribution. Retain the exact local observation and measure against narrow alternatives if revisited.

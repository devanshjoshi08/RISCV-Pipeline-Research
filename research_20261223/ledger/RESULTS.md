# Cumulative summaries recover all folds, with a steering cost

[Plan](PLAN.md) · [competing design](../branches/theater.hh) · [steering baseline](../literature/steering/nets.py). A candidate mathematical construction with negative practical pressure. Do not interpret these counts as area, energy, critical-path time or a contribution claim.

Normalize each cumulative prefix to the newest symbol at bit 0 at its boundary. In a circular array keep the 50-bit cumulative prefix P[g] every eight events, plus six bits of the immediately preceding 40-bit word. Rotation distributes over XOR. Thus the XOR of P[g+1] with P[g] rotated by 40 positions within each of the 23-, 13- and 14-bit folds gives all 50 ordinary folds of W[g]. Select a prefix inside W[g] and apply an ordinary partial fold update. Then subtract the rotated prefix at the desired window start by XOR. Wrapped storage works even when multiple windows share old input bits. Unfinished current words reside in a separate live register. On rollback, restore the correct partial raw word even when the old suffix remains physically stored.

**Extraction.** One difference of 50-bit prefixes can reconstruct any 40-bit word. Direct inversion over the original rows needs up to 16 folded equations per bit, i.e. as many as 32 input bits. Allow extra selected raw bits in each record. With mask `0x9e01000000` every raw word bit is the XOR of at most eight physical inputs. The [independent decoder](verify.py) enumerates all equations up to that limit without a solver, checks identity for every raw bit by linearity and uses the resulting map throughout. A [solver](shortcut.py) with Z3 4.15.4 gives minimum 6, 9, 13 raw bits at respective limits of 8, 6, 4 inputs per output at n=40. These restricted minima assume original cumulative rows with adjacent differences and untransformed raw helpers. Intermediates may be shared but arbitrary recodings are outside the model. [Other sizes](upper.csv) with unequal bounds are incomplete searches under per-check time limits. The column max_xors counts allowed operands, not gates.

**Rollback.** [Two 40,000-step streams](roll.txt), each at 142 and 188 slots, pass 821,688 width-specific comparisons plus all outgoing symbols against direct bit definitions. Each layout sees 397 redirected paths and 65 full-distance restores. A first test generator was invalid because it moved the oldest legal checkpoint backwards after a squash. For example, with 142 slots, writing boundary 17 has overwritten −125. Rolling back below 128 does not authorize querying position zero again. The corrected generator holds a monotone retirement floor. Stale rows remain untouched past the surviving tip. The random streams verify temporal behavior sampled at the live head, the retirement floor and a random in-flight location. They do not cover every event interleaving.

**Cost.** [Bank conflicts](banks.csv) compare static nonreplicated assignments with one word per bank per independent read and all physical group phases. The record offsets relative to a group are the tap frame, plus one earlier endpoint per tap and a newer endpoint for a completed current group. The [first geometry screen](geometry.csv) charges only forward reads, where the current word is live. [Steering](route.csv) charges all 42 records for a completed recovery group. A single lane needs 34 or 35 records, yet the union of co-demanded differences across lanes fills all 142 residues. No two words can share a static bank under that assumption. The sparse tap frame admits 71 pairs. A 94×2 banked cumulative ring avoids conflicts through padding. Using the same pruned cyclic multiplexer network rules and counting each 2:1 selector once, the eight-event comparison is

| Record format | Array bits | Cold group data bits | Selection muxes |
|---|---:|---:|---:|
| Raw taps plus 17×500 anchor bits | 14,180 | 1,780 | 26,760 |
| Cumulative plus six helpers, 142 registers | 7,952 | 2,352 | 42,560 |
| Same encoding, 94 two-entry banks | 10,528 | 2,352 | 32,536 |
| No helpers, 94 two-entry banks | 9,400 | 2,100 | 29,050 |

These numbers exclude common live state, partially written group storage, row bypass, metadata, rotation of recovered terms, helper decoding, tap calculation, anchor recovery logic, physical wiring, control, simultaneous queries, clock rate and array synthesis. Much of the mux would be logic around small register banks. Other K tap entries are arithmetic estimates only. The raw-prefix and sparse-anchor split needs layout-specific coverage checks. A 5,640-bit direct raw circular history is still the key area baseline if full recomputation meets timing. A small storage reduction alone is weak evidence. The disjoint inverse overhead and steering pressure argue against escalating this variant currently.

From the research root, output paths below are examples for a clean reproduction directory. The optional search uses the solver environment in [congruence](../congruence/PLAN.md).

```sh
python3 -B ledger/algebra.py > ledger/geometry.csv
PYTHONPATH=scratch/congruence/lib python3 -B ledger/shortcut.py > ledger/upper.csv
python3 -B ledger/banks.py > ledger/banks.csv
python3 -B ledger/route.py > ledger/route.csv
python3 -B ledger/verify.py > ledger/roll.txt
```

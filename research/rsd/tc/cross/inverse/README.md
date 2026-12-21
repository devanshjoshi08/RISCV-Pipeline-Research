# Which row and tag wires can carry an extra flag?

At a fixed fetch address, **one XOR at row 7 or tag 8 suffices** for the equality flag at all three short banks. Putting the same flag on both wires also works. Giving the two wires separate flags preserves the full native key and both flags. Only the 16-bit bank uses all four possible flag pairs per native key.

These results concern key equality. A tagged bank stores one current tag and prediction counter per row. Siblings with different tags in one row cannot reside together. The algebra assumes arbitrary binary histories at one bank input. Reset padding, path constraints, speculation, training and allocation can restrict the keys a processor actually encounters.

## Native keys and parity checks

Use [SoomRV's pinned key equations](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/TagePredictor.sv#L54-L81) with the [per-bank procedural lifetime correction](../../second/core/adapter.py). Both [prediction and training](../route/patch.py) use the same transform on their respective inputs. The PC here is the 31-bit halfword fetch address A supplied to TAGE. Remove its constant contribution by XOR before checking a key.

    C(A).row = A[7:0] ⊕ A[15:8] ⊕ A[23:16]
    C(A).tag = A[8:0]

Let x be the newest W bits in h, with bit 0 newest, and y the adjacent older W bits. All sums in the key equations are XOR. Define

    d[j] = x[j] ⊕ x[(j+1) mod W]
    R[i] = sum of x[j] over j mod 8 = i
    T[t] = sum of d[j] over j mod 9 = t

Here 0 ≤ j < W. The native key K(x) = (R,T) is linear after removing C(A). A complete set of independent zero checks describes precisely its image. Call the vector of checks on any key its syndrome.

**W = 4 or 8.** The first W row bits equal x. A complete set of 17−W independent checks is

    R[i]                                                  for W ≤ i < 8
    T[t]                                                  for W ≤ t < 9
    T[j] ⊕ R[j] ⊕ R[(j+1) mod W]                         for 0 ≤ j < W.

Each check has a separate high row or tag pivot, while the low W row bits are unconstrained. The 17 single-wire syndromes are all distinct and nonzero. A low row bit enters two neighboring edge checks, a different pair for each bit. Every other bit appears in just its own check.

**W = 16.** Two independent checks suffice.

    P = T[0] ⊕ T[1] ⊕ … ⊕ T[8]
    S = R[1] ⊕ R[2] ⊕ … ⊕ R[7] ⊕ T[0] ⊕ T[2] ⊕ T[4] ⊕ T[6]

P vanishes because each x bit enters two circular differences. The tag terms in S expand to d at 0,2,4,6,9,11,13,15. Bit x[0] enters twice, x[8] never enters, and every other bit enters once. Those other bits sum to R[1] through R[7] combined.

For completeness take K(x) = 0. The bytes of x agree because R = 0. Hence d repeats every eight positions. T[7] = d[7] = 0, and T[j] = d[j] ⊕ d[j+1] = 0 for j from 0 through 6. Thus d is zero and x is constant. Both constant words map to zero. The kernel consists of 0x0000 and 0xffff, giving image dimension 15. P and S are independent and therefore complete. Every native key has exactly two complementary x words.

## Which injections are reversible?

For a flag b added by XOR mask M, the syndrome of K(x) ⊕ bM equals b times the syndrome of M. A nonzero syndrome recovers b, after which undoing the XOR recovers K(x). If the syndrome is zero then M is itself a native image. The two flag choices give identical sets of keys whenever both choices occur at every native key. This condition holds separately for equality e = [x = y] and the older bit u = y[0] = h[W]. For two independent binary flags, the two mask syndromes must be nonzero and different to distinguish all four pairs.

| W = 16 wire | (P,S) | Can carry one flag? |
|---|---|---|
| Row 0 | 00 | No |
| Rows 1 through 7 | 01 | Yes |
| Tags 1, 3, 5, 7, 8 | 10 | Yes |
| Tags 0, 2, 4, 6 | 11 | Yes |

At W = 4 and 8 every single wire works, as does every pair of distinct wires for separate flags. At W = 16 there are 7·5 + 7·4 + 5·4 = **83 of 136** unordered wire pairs with independent syndromes. No two row wires suffice. Two tag wires can work, for example tags 8 and 0. The tag-only choice keeps the row path unchanged and places all siblings in the same slot.

Concrete failures at W = 16 follow directly from the native image. Write h in hexadecimal as y followed by x.

- K(5455) has just row bit 0 set. Putting e on that wire merges 00000000 with 00005455. Putting u there merges 00010000 with 00005455.
- K(0381) has just row bits 1 and 7 set. Using these wires for e and u merges ffffffff with 00000381.
- K(0202) has just tag bits 1 and 8 set. Using these wires for e and u merges ffffffff with 00000202.

[check.py](check.py) constructs a legal collision for each failing wire and pair. For a hidden mask choose a history whose native key is zero and whose active flags produce that mask. Match it against a nonzero x mapping to the mask, with y = 0 so both flags vanish.

## Direct inverse for the tested modes

Use (P,S) as above at W = 16. At W = 4 use (T[8], R[7]). At W = 8 use (T[8], R[7] ⊕ R[0] ⊕ T[7]). These selected checks suffice for the tested wires. They need not constitute a full check basis at the shorter widths.

After removing the address, P recovers the XOR applied to tag 8 and S recovers the XOR applied to row 7. Toggle those two bits back to obtain the full native key. This inverse is a proof technique. The predictor need only generate the forward keys.

| Mode | (P,S) | XORs into key per bank and port |
|---|---|---:|
| Raw | (0,0) | 0 |
| Repeat or Q | (e,e) | 2 |
| Older | (u,u) | 2 |
| Tag | (e,0) | 1 |
| Row | (0,e) | 1 |
| Two | (e,u) | 2 |
| Placebo | (d[0],d[0]) | 2 |

The placebo bit is a function of the native key. It equals R[0] ⊕ R[1] at W = 4 and 8. At W = 16 add T[8] = x[8] ⊕ x[9] to that expression. Thus placebo has exactly the native partition at a fixed address. Using x[0] alone would separate complements at W = 16.

A direct binary gate implementation of e uses W XNORs and W−1 ANDs, before the output XORs. Across both ports and three banks that gives 56 XNORs and 50 ANDs for equality, plus 6 output XORs for Tag or Row, or 12 for Q or Two. Older wires u directly into the output XORs. Two keeps equality off the row input. These are Boolean expressions before sharing, synthesis, fanout or routing, with modes held fixed. They do not bound timing or physical cost. They require no extra stored history, rows, tags or ports.

## How many children can occur?

At fixed x, e = 1 forces u = x[0]. Both u values occur for e = 0. Thus there are three flag pairs per native key at W = 4 or 8. At W = 16 complementary x values share a native key and have opposite x[0]. Both e = 1 pairs now occur. Each has exactly one preimage (x,y) per native key. Each e = 0 pair has 65,535 preimages. The 32,768 native keys times four children fill all 131,072 possible row and tag combinations. Two recovers the exact x on equality at W = 16 using u to orient the complementary pair. On inequality it still permits complementary x values.

For a fixed native key, changing at most one output coordinate permits at most two encoded values. Three or four legal flag pairs therefore require at least two varying output coordinates. Two attains that bound. A single split needs only one varying coordinate, attained by Row and Tag. These bounds count affected key positions under a fixed choice of wires.

The table counts **possible keys / reachable row indices** at one address over arbitrary histories. Counts do not imply simultaneous residency.

| Mode | W = 4 | W = 8 | W = 16 |
|---|---:|---:|---:|
| Raw or placebo | 16 / 16 | 256 / 256 | 32,768 / 256 |
| Tag | 32 / 16 | 512 / 256 | 65,536 / 256 |
| Q, older or row | 32 / 32 | 512 / 256 | 65,536 / 256 |
| Two | 48 / 32 | 768 / 256 | 131,072 / 256 |

Q, older and row put the two children of a native key in different rows. Two uses two rows for up to four children, with both e values sharing one row at each u where they occur. Every row at W = 16 can be requested with 128 native tags, 256 tags under a single split, or all 512 under Two. [TageTable](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/TageTable.sv) can hold one of these tags at a time. A shared row can affect allocation even if tags differ.

## Which addresses can share a full key at W = 16?

For two fetch addresses compute Δ = C(A) ⊕ C(B), and evaluate the checks on Δ. The table gives the exact criterion for intersection of the two possible full-key sets over unrestricted histories.

| Mode | Required (P,S) on Δ |
|---|---|
| Raw | 00 |
| Row | 00 or 01 |
| Tag | 00 or 10 |
| Q or older | 00 or 11 |
| Two | Any |
| Placebo | 00 or 11, and L(Δ) = 0 |

Here L = R[0] ⊕ R[1] ⊕ T[8]. Each possible set translates a common linear space by C(A), so the sets are equal or disjoint. For one flag the space is the native space enlarged by its mask. Both flags in Two span the whole key space. For placebo let M toggle tag 8 and row 7. The transformed key v ⊕ L(v)M for native v has P = S and L = 0 since L(M) = 1. These two independent constraints are complete because the inverse preserves dimension 15.

For example, halfword address XORs 0x200, 0x10 and 0x08 give syndromes 01, 10 and 11 respectively. Each permits overlap for a different one of Row, Tag and Q. Placebo permits overlap at 0x08 and removes native overlap at 0x600. Even the fixed-partition control can change cross-address aliasing. This criterion concerns the *possibility* of identical keys. Actual conflicts also depend on the dynamic histories, row occupancy, allocation and timing of updates.

## Reproduce

Run from `research/rsd` with assertions enabled. The first command uses only Python. The optional second command needs Verilator (tested with 5.052), Make, a C++ compiler and either a clean [pinned SoomRV checkout](https://github.com/mathis-s/SoomRV/tree/e680967754fc79d727e9919011e5cdcaee2cdb25) or the already patched route source tree.

```sh
python3 -B tc/cross/inverse/check.py
python3 -B tc/cross/inverse/rtl.py "$SOOM"
```

The first command enumerates every x, all 17-bit masks and every single-wire and wire-pair placement. For each x, y equal to x, x XOR 1 and x XOR 2 exhaust the possible (e,u) pairs. Multiplicities account for all other y. The checker validates the inverse, image sizes, possible rows and all W = 16 address-offset criteria.

[rtl.py](rtl.py) verifies source digests and runs a one-worker temporary build with the actual patched predictor, table and counter modules. [probe.cpp](probe.cpp) checks 197,424 input vectors per mode with independently varied addresses and histories on both ports. All seven modes passed on both source paths, giving 13,819,680 key comparisons per invocation across five banks. Widths 32 and 64 serve as raw controls. Only combinational key outputs are checked. The test does not clock the tables, exhaust all addresses or validate pipeline behavior.

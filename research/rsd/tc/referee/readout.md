# When the longest bank separates a periodic exit

Use the P12 encoder (W=30, K=22, C=157), a single fixed PC, and the 4,096-bit compact TAGE. A key means the pair (index, tag) for its longest bank. At fixed PC the [post-fold transform](../../e24/Table.sv) is bijective. From the index, recover the high fold bits by undoing the tag mixing, then undo index mixing for the low bits. Equality of keys therefore reduces to equality under a linear 30-to-14 fold H. Let u_j denote input bit j, numbered from the newest bit, and e_i denote output coordinate i.

Use warmed [episodes](../diagnostic/PLAN.md) of length n+1 = mp with 30 ≤ n ≤ 157 and p dividing 12. Flip the final outcome of each episode. Compare the pre-event words at j < n and n for j congruent to n modulo p. They share an unperturbed 30-bit template R. The requirement is that the two keys always differ.

## Exact criterion

Let A span the images under H of u_22 through u_28. Define D_j for the 30 short offsets.

| j | D_j |
|---|---|
| 0–9 or 12–21 | u_j |
| 10–11 or 22–28 | u_j + u_29 |
| 29 | u_29 |

**Protection holds if and only if A has rank seven and all 30 H(D_j) lie outside A.** The 128 warmed episodes of one constant direction followed by its complement suffice to test the whole family.

For j < 30 the previous flip lies at position j, with no other flip in the window. For j < 12 the next check at j+12 fails. At j = 10 or 11 that check is outside K and the short marker complements bit 29 relative to R. Its reference bit 5 is unchanged. For j ≥ 12 the first failed check is at j. This gives exactly R + D_j over binary coordinates. For 30 ≤ j ≤ n the previous flip is the first failure in the extended suffix, giving R + ((157−j) shifted left 22). Subtracting the common R establishes sufficiency. Necessity already follows on uniform runs. The n=157 episode compares every nonzero seven-bit value against zero. For each j < 30 the 128 possible n compare H(D_j) with every element of A.

## Minimum changes relative to H(u_j) = e_(j mod 14)

Four disjoint conflicts (8,22), (9,23), (12,26), (13,27) each require a change. Additionally (0,28) and (14,28) both conflict. Each pair (j,b) witnesses failure on n=157−2^(b−22). Five changed input columns are necessary. With only five, bit 28 must change and 14–21 must stay. Their ordinary deviations occupy e_0 through e_7. Seven independent one-hot age images cannot fit in the six remaining slots. Thus at least six changes are required for one-hot columns.

* The first five rewires (0,8,9,12,13 to 2,3,4,5,6) fail at n=93, j=14. For zeros then one, the two words are 0x4000 and 0x10000000.
* **mix5** moves 8,9,12,13 to 3,4,5,6 and changes 28 to e_0 + e_7. Its age span has basis e_8 through e_13 plus e_0 + e_7. Single short deviations fall outside that span. All marker deviations set coordinate 1.
* **wire6** moves 0,8,9,12,13,14 to 2,3,4,5,6,7. Its age span uses e_8 through e_13 and e_0. Ordinary deviations now occupy only coordinates 1 through 7. Markers again set coordinate 1.
* **Parity** adds e_7 to each age column. The span has rank seven, even weight and coordinate 1 clear. Ordinary deviations have odd weight. Marker deviations set coordinate 1.

These minima count changed columns. They establish no hardware delay or routed cost optimality.

## Counterexamples and independent checks

[parity.cpp](parity.cpp) directly scans 157 pre-event bits, forms a key and exhausts the stated episode family. [Output](native.txt) uses fixed5 for mix5 and fixed6 for wire6. All five maps separate 128 ages at fixed phase and 4,096 phases at fixed age. Together the 524,288 full words still occupy just 16,384 keys with 32 words per key by linearity.

| Conflicting pairs | Pairs | Standard | Parity | Failed five | mix5 | wire6 |
|---|---:|---:|---:|---:|---:|---:|
| P12 same phase | 372,764 | 16 | 0 | 2 | 0 | 0 |
| P12 different phase | 2,004,012 | 74 | 88 | 36 | 28 | 38 |
| P2 constant episodes | 23,936 | 16 | 0 | 6 | 4 | 4 |

Counts cover all 4,096 primitive rotations in 46,374 aligned P12 episodes, plus constant episodes using the P2 encoder. Only pairs with opposite actual labels are counted. Parity increases the different-phase count. P2 has ordinary single deviations at 10 and 11, defeating both minimum rewires. Restarting truncated words can also defeat each proposed fix. For parity, restart 1100 after n=156 and a terminal flip, then compare j=0 with the exit. Even a uniform run fails without warmup. At zero reset the first run of zeros followed by one has identical zero codes at entry and exit. None of these pair counts predicts table allocation, interference, direction errors or cycle differences.

## Model-specific corollaries

**Linear width alone.** If fold width is free and only the exit condition matters, eight output bits are necessary and sufficient. A seven-dimensional age span requires at least one additional dimension for a short deviation outside it. For an eight-bit construction, send 22 through 28 to seven distinct basis coordinates, 10 and 11 to the first, and all remaining positions to the eighth. Each short deviation sets the eighth coordinate. This example deliberately disregards distinctions between phases and has no associated accuracy claim.

**Standalone XOR count.** Fix width 14, separate downstream logic, two-input XOR gates, unrestricted free fanout and free routing. With exactly five changed columns, every input is necessary. Each of the five changes touches an ordinary singleton deviation or an age column, neither of which may be zero. Unchanged columns are nonzero. At least one column must affect two outputs by the one-hot lower bound.

In the circuit graph keep only nodes with a path to an output. There are 30 inputs and G gates. Each gate has two incoming wires. Count connected components after ignoring wire directions. Each component reaches at least one output, and some component contains two outputs because they depend on the same input. Thus there are at most 13 components. A graph with 30+G vertices and at most 13 components needs at least 30+G−13 edges, so 2G ≥ 30+G−13 and G ≥ 17. The separate XOR trees for mix5 meet this bound with 31 input occurrences over 14 nonempty outputs. For one-hot columns the same argument gives at most 14 components and G ≥ 16. The wire6 trees attain 16. These are counts for the fold alone, with no opportunity to merge it with the encoder, index, tag or PC mixing. They do not bound physical area or delay.

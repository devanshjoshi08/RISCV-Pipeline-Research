# What the 17-bit separation result establishes

The [checker](spread.py) verifies the [two proposed changes](../spread/PLAN.md) and a separate mathematical control. It exhausts the eligible feature domain at one packet address, tests both saturation cases, checks every single first mismatch below eligibility for every template, and counts aliases with the entire nonperiodic low-word domain by linearity. It compares the input-bit moves before the fold with an independent expression for the final key. Run from this directory with Python 3.10 or later and assertions enabled.

```sh
set -eo pipefail
python3 -B spread.py | cmp - spread.csv
```

## Domain and result

Fix the address and remove its common row and tag XORs. Use the [native 32-history key K](FIXED.md) with eight row and nine tag bits. Eligibility means that the low 32 bits repeat a 12-bit template p, newest bit first. Let n be the first mismatch at distance 12, capped at 64 for a full match, and let d=max(0,63−n). Every pair (p,d) is attainable in the synthetic model by repeating p and flipping position 63−d. A full match also has d=0. All subsequent older bits are immaterial once the first mismatch has been determined. Thus this theorem concerns 17 features. It cannot distinguish all 64-bit words, longer saturated lengths, PCs sharing a table, or templates across the rest of the predictor.

Let W(p) be p repeated to 32 bits, and let the literal key L equal K applied to W(p) XOR ((0x60 XOR d) shifted left 24). All sums below are XOR. R and T denote the row and tag after removing the address. Each quantity is affine in the 12 template and five distance bits. The [results](spread.csv) are exact.

| Mapping | Rank | Keys used | Pairs per key | Changed pairs vs literal | Output coordinates ever changed |
|---|---:|---:|---:|---:|---:|
| Literal | 15 | 32,768 | 4 | 0 | 0 |
| Spread | 16 | 65,536 | 2 | 65,536 | 6 |
| Complete | 17 | 131,072 | 1 | 98,304 | 7 |
| Two final tag bits, mathematical control | 17 | 131,072 | 1 | 98,304 | 2 |

The [simulator patch](../spread/patch.py) moves the literal mask difference from bit 26 to 31 and restores bit 26. It applies the final complete-mode bit to tag 0 of the 32-history bank on both ports. The bit uses the original history, gated by eligibility. Below eligibility both changes vanish. The synthetic checker tests this function. It does not establish full pipeline wiring or timing.

## Why the two changes suffice

1. **Literal has two independent collision directions.** Complementing p leaves all the adjacent differences unchanged and flips four inputs to every row bit. A second collision adds 0x161 to p and 7 to d since K(0x61161161)=K(0x07000000). These span the entire kernel. The [eligible-set count](FIXED.md) gives 32,768 literal keys, and the checker independently spans the 17 binary input columns.
2. **Two scalar tests expose the missing bits.** Put P equal to the parity of T and Q=R[4] XOR T[1] XOR T[4]. Adjacent differences wrap at 31, so every history-only K has P=0. For W(p) XOR (b shifted left 24), Q=b[5] XOR b[7]. To see this, R[4]=p[0] XOR p[8] XOR b[4]. Tag bits 1 and 4 together sum differences at positions 1, 10, 19, 28, 4, 13, 22 and 31. Their sum equals R[4] XOR b[5] XOR b[7]. Literal therefore has Q=1.
3. **Spread restores the age dimension.** It adds d[2] times (row 0x84, tag 0x198). Q becomes 1 XOR d[2]. Equal spread keys now imply equal d[2], so the two outputs have the same perturbation and equal literal keys. The second collision direction always toggles d[2]. Only template complementation remains. All keys of parity zero now occur twice. No transformation solely before the native fold can exceed 65,536 such keys.
4. **Complete restores template orientation.** It adds p[0] to T[0]. Q is unchanged and P becomes p[0]. Equal outputs imply equal p[0], eliminating the complement collision. The 131,072 pairs occupy the complete 17-bit space.
5. **A smaller output support is possible.** Starting from literal, add p[0] to T[0] and d[2] to T[1] on eligible inputs. Q again determines d[2], and P=p[0] XOR d[2] gives p[0]. The same proof gives a bijection with unchanged rows and just two modified output bits. This control was constructed for the proof. The comparison gives no estimate of its timing or prediction accuracy.

## Sharp scope of minimality

If A is the linear part of any affine replacement, rank(A) ≤ rank(L) + rank(A−L), where rank(L) refers to the linear part. A bijection therefore requires a rank-two difference or larger, including at least two changed output coordinates. Complete attains rank two. Spread attains the minimum rank-one difference to reach rank 16. A separate lower bound covers arbitrary replacements. At most one input per occupied literal key can keep its old output under an injection. At least 131,072−32,768=98,304 pairs must change. Complete attains this bound exactly because it changes a key iff d[2] or p[0] is one. The two-tag construction attains both bounds too. These are statements about feature-to-key maps. Neither rank nor the number of affected coordinates establishes a minimum gate count, logic depth, area or cycle cost.

## Unavoidable aliasing with unchanged nonperiodic words

The raw K spans all 65,536 even-parity keys, as checked by taking the span of its 32 columns. Each has 2¹⁶ low-word preimages. The eligible templates occupy 2,048 raw keys twice each. Removing all 4,096 eligible words leaves 65,534 or 65,536 nonperiodic low words per even-parity key. At any fixed address every bijection onto 17 bits therefore gives exactly 65,536 eligible pairs sharing a key with some unchanged nonperiodic word. The other half are disjoint from nonperiodic keys at that address. Arbitrary addresses translate the parity class by their tag contributions. The CSV counts one cross pair per eligible (p,d) and nonperiodic low word having the same key. It gives no special weight to common histories. All 256 physical rows are shared. In particular a tag distinction cannot guarantee retention or prevent replacement in a direct-mapped row.

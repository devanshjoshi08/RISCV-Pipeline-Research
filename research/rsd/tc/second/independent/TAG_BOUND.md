# A sharp bound for changing tag bits only

Fix the lookup address. Work over the binary field on the **entire** feature cube of n independent bits. Write the original key as Ax + b, with r row bits and t tag bits. Let a be the rank of A, q the rank of its row part, and k=n−a. Assume every feature bit is available and each tag bit can be XORed independently. All ranks refer to linear parts. The constant b only translates the keys.

**An injective repair preserving every row is possible exactly when n ≤ q+t.** Whenever feasible, a single construction attains all three bounds below.

| Quantity | Minimum | Scope of lower bound |
|---|---:|---|
| Mutable output coordinates that ever differ | k | Any injection |
| Rank of the linear part of the key difference | k | Affine injections |
| Feature vectors whose key changes | 2ⁿ−2ᵃ | Any injection |

## Proof

Each occupied row has `2^(n−q)` feature vectors. There are only 2ᵗ tags in that row, proving necessity. For sufficiency let T be the output subspace with zero row bits. Projection onto rows has rank q on im(A), so the intersection of T with im(A) has dimension a−q. Hence the tag axes span t−a+q dimensions modulo im(A). This is at least k under the stated condition. Select k coordinate tag axes independent modulo im(A) and form a matrix U with these columns.

Select any a independent columns of A. Let V project x onto the remaining k input coordinates. On ker(A), V is injective because a vector in the kernel vanishing on those k coordinates would be a dependence among the chosen a columns. Therefore V restricts to an isomorphism from ker(A) onto the k-bit cube. Any pairing of the selected tag and input coordinates works.

Use Ax + b + UVx. An equality of repaired outputs implies AΔx = UVΔx. The two images intersect only at zero. Thus Δx belongs to ker(A) and VΔx=0, implying Δx=0. Exactly k output coordinates can differ, rank(UV)=k, and the 2ᵃ vectors in ker(V) are precisely those retaining the old key.

Each occupied original key has 2ᵏ preimages. If changes were confined to fewer than k output positions, the possible repaired keys in one such fiber would be too few. At most one preimage per old key can retain it under any injection. For affine repairs rank subadditivity gives n ≤ a + rank(difference). This proves all three lower bounds, including k=0.

## Application and limits

The [literal map](SPREAD.md) has n=17, r=8, t=9, q=8 and a=15. Tag bits 0 and 1 are independent modulo its image, as witnessed by tests P and Q there. The newest template bit and distance bit 2 distinguish the four elements of its kernel. Their two XORs change 98,304 feature vectors and preserve all rows. The spread-plus-complete construction also changes 98,304 keys but changes some rows. These statements give no minimum gate count, delay, energy or prediction error. Different physical addresses may still alias. The bounds count features once each regardless of their occurrence in execution.

If only m specified tag outputs can change, include the other t−m outputs among the immutable coordinates and recompute q for that larger projection. If the only available auxiliary input signals are affine with linear part B, a necessary condition for any repair computed from the old key and those signals is ker(A) ∩ ker(B) = {0}. Together with the capacity condition it suffices for XOR repair. Choose k available signals with independent restrictions to ker(A) in place of V. Signal constants translate the unchanged set into a coset of the same size.

For a general nonlinear key, arbitrary row-preserving reassignment with unrestricted feature access requires and suffices that the **largest** row have at most 2ᵗ preimages. A one-bit row given by the AND of two feature bits occupies both rows but sends three inputs to one of them. A single tag bit cannot separate that row. Sparse domains, eligibility gates and unavailable inputs also require separate analysis.

## How many such repairs exist here?

Count only changes that XOR one uncomplemented feature bit into each of two distinct tag positions, with no constants. The [literal kernel](SPREAD.md) has basis (0xfff,0) and (0x161,7) in template and distance coordinates. Across those basis vectors the nonzero input-coordinate restrictions (1,1), (1,0) and (0,1) occur 4, 8 and 3 times. The two remaining coordinates vanish. Therefore 4×8 + 4×3 + 8×3 = 68 unordered input pairs distinguish the kernel. In the quotient described by (P,Q), every tag axis toggles P but only tag bits 1 and 4 toggle Q. Exactly 2×7 = 14 unordered tag pairs are independent. Both independence conditions are necessary. Losing input rank leaves a kernel collision, and losing tag rank leaves the repaired image inside a proper affine subspace. Either assignment works, giving **68×14×2 = 1,904 distinct repairs**. Their maps differ somewhere on the full feature cube. Their interactions with other histories and addresses can differ, so measuring one cannot establish performance for all.

## Small exhaustive check

This standalone Python 3.10+ check tests every binary matrix in the stated ranges with at most 12 entries. Greedy basis selection chooses input and tag coordinates independently. It checks the row constraint, rank, exact changed set size and all infeasible cases. Translations are omitted since they preserve equalities. The run checked 11,296 feasible and 13,632 infeasible cases.

```python
from itertools import combinations, product

def independent_pairs(vectors):
    return sum(bool(x and y and x != y) for x, y in combinations(vectors, 2))

inputs = [((0xfff >> j) & 1) | ((((7 << 12) | 0x161) >> j) & 1) << 1 for j in range(17)]
tags = [3 if j in (1, 4) else 1 for j in range(9)]
assert (independent_pairs(inputs), independent_pairs(tags)) == (68, 14)
assert 2 * independent_pairs(inputs) * independent_pairs(tags) == 1904

def basis(columns):
    image, keep = {0}, []
    for j, c in enumerate(columns):
        if c not in image:
            image |= {x ^ c for x in image}
            keep.append(j)
    return image, keep

passed = infeasible = 0
for n, r, t in product(range(5), range(3), range(4)):
    if n * (r + t) > 12:
        continue
    rows = (1 << r) - 1
    for A in product(range(1 << (r+t)), repeat=n):
        image, kept = basis(A)
        occupied = {v & rows for v in image}
        free = [i for i in range(n) if i not in kept]
        axes = [1 << (r+j) for j in range(t)]
        _, independent = basis(list(A) + axes)
        selected = [axes[j-n] for j in independent if j >= n]
        if (1 << n) > len(occupied) * (1 << t):
            assert len(selected) < len(free)
            infeasible += 1
            continue
        k = len(free)
        assert len(selected) >= k
        D = [0] * n
        for i, v in zip(free, selected):
            D[i] = v
        assert all((v & rows) == 0 for v in D)
        assert len(set(D) - {0}) == k
        assert len(basis(D)[0]) == 1 << k
        assert len(basis(x ^ y for x, y in zip(A, D))[0]) == 1 << n
        unchanged = sum(all(not (x >> i & 1) for i in free) for x in range(1 << n))
        assert unchanged == len(image)
        passed += 1
print(passed, infeasible)
```

# Extensions and failure cases

Use [the same notation](README.md). Results concern minimal online state under a deterministic decoder, with no timing, wiring or combinational-area constraints. All equalities below are exact for the stated outputs. [classes.py](classes.py) checks small instances by enumerating histories, without calling the hardware model.

## A count without a uniqueness hypothesis

Permit a separate cap Cp ≥ W per period, with every p ≤ M. Let A(i) be the set of distinct i-bit words of period p for at least one p with Cp > i. Take all strings newest first. The exact required state count for M recent bits and the vector of capped lengths is

    N = 2^M + sum over i ≥ M of |A(i)|.

Start a binary tree at each possible M-bit word. A prefix x of length i is an internal node exactly when x belongs to A(i). In that case some still-active p predicts exactly one of the two possibilities at bit i. Its length separates the two children. A prefix outside A(i) already fixes every length, so there is no further split. Every leaf has a finite witness obtained by filling older bits arbitrarily. The number of leaves equals the original number of roots plus the number of splits. Each leaf determines an output. Any two leaves differ in a recent bit or in a capped length at their first split. The single-error insertion argument in [README](README.md) gives an online transition using these outputs. This also proves attainment by indexing the leaves, with no promise of a low-cost hardware mapping.

A requirement to decode W for a chosen set S of M-bit contexts adds |S minus A(M)| states. Where the tree already splits, the oldest bit follows from any active period by testing whether its required length reaches W. Elsewhere exactly one extra state per protected context is necessary and sufficient. Appending y only uses M raw bits and the lengths.

If all periods obey p≤K≤M and K need be literal, each K-prefix group can use at most 2^(W−K) states. Apply the tree count separately within each group. If instead exact W is required whenever K fails, add (2^K−|A(K)|)·2^(M−K) to N and compare with 2^W. Both counts reduce to [the earlier bound](README.md) under a unique extension and a common cap. This result also covers rare overlaps where a single age is inadequate.

### Counterexample to indiscriminate addition of periods

With W=30, K=22 and P={11,13}, the threshold is 23. Two incompatible plans for the same newest 22 bits are

| Period | Newest 22 | Next seven older |
|---|---|---|
| 11 | 0101010101001010101010 | 0101010 |
| 13 | 0101010101001010101010 | 1001010 |

A priority rule always selecting 11 at K treats both a stream matching 13 through 157 and the same stream broken at position 30 as short. Their first 30 bits and codes coincide. Their capped L13 values are 157 and 30. Choosing 13 first has the symmetric problem.

There are 10,236 matching K words and 10,238 matching M words. Two prefixes admit two different continuations. Beyond M the count remains 10,238. With literal K each of these two groups needs 128+2(C−29) states, so C≤93. With movable bits and raw W on K-failures the cap is 29+floor(128·10236/10238)=156. At C=157 there are 256 missing states. Lowering C to these bounds suffices by tree indexing. This is a failure of the larger family. All subsets of periods 1–12 at K=22 satisfy the uniqueness hypothesis.

## Moving the oldest-bit losses

For compatible templates and C≥W the 2^M−A M-bit contexts that fail before M are the only candidates for losing the oldest bit. Pick any A(C−W) of them. Preserve W in all others. The count above equals 2^W, and the signatures admit deterministic transitions. Thus each placement is possible in principle. The simple marker in [PhaseUnion](union.hpp) keeps K literal and concentrates all losses inside the matching K classes.

[OneShot](oneshot.hpp) instead keeps 21 bits literal for W=30 and a single p≤21. It deliberately changes the exact-W-on-failed-22 specification. Let R be the 30-bit extension from the newest p bits.

* At L=21, when bits 22–28 differ from R as a group, store bit 29 opposite R[29]. This frees exactly 127 codes per phase whose top bit agrees with R. The untouched group with bits 22–28 equal to R retains its real top bit.
* For 30≤L<157 store R XOR (1<<21) XOR ((157−L)<<22). These are exactly the freed codes. Saturation, L<21, lengths 22–29, and every other case store raw 30.
* Detect a special code by comparing with R. Among bits 0–21 only bit 21 differs, bit 29 agrees, and some bit in 22–28 differs. Recover the periodic M and read the XOR field. At raw R the age is saturated. Otherwise the first discrepancy gives the length. These outputs determine the next encoding by the same shift and length recurrence.

[verify_oneshot.cpp](verify_oneshot.cpp) checks all raw W words and ages at p=2 and p=12. The alternative restricts disturbance before entry to one length. That does not ensure lower prediction error. The [development comparison](../screen/report.txt) includes both alternatives, modes 42 and 43.

## Finite reset changes the answer

For a single p suppose the length counts only the n real events, including L=n for n<p. Require zero-padded M and exactly W padded bits if L<K, with no literal-bit constraint. Relative to the unlimited-zero definition, the exact extra states are

    F = (2^p−1) + (M−p)·2^(p−1).

All mature outputs remain reachable. A cold output is new only if n<M, the finite suffix is periodic through all n, and the padded M implies a longer period. Any mismatch inside the finite word determines the same length even after padding. For n≥M a finite match that ends at n can be realized in a mature history by introducing a mismatch there, with no condition on padding beyond M. For n<p all 2^n cold words are new. For p≤n<M, precisely half the 2^p periodic templates continue on the next padded zero. They are distinguished by n and the padded word. These cold outputs are sufficient online. For L<p simply increment L. Otherwise use the usual error recurrence with the p newest bits.

For W=30, K=22, p=2, F=57. The cap becomes 157−ceil(57/4)=142. Adding literal K on top of exact W outside K is even stronger. With newest K equal to one followed by 21 zeros, all 256 raw extensions must be encoded. The one-event prefix containing a single one needs a 257th code for L=1. It cannot fit at any C≥W. The original zero reset explicitly avoids the finite-age requirement.

## Other local rules and nonuniform caps

For a fixed Boolean function g on d bits with 1 ≤ d ≤ K ≤ M, replace the older bit expected at position i≥d by g(x[i−d],…,x[i−1]). The first-error proof still works. Each d-bit seed determines a unique continuation to the past. With a common cap the count and marker follow with p replaced by d, using the appropriate template. A zero-valued reset is valid if g(0,…,0)=0. In general initialize to the chosen representation of the padded prefix.

With 1 ≤ d ≤ M, a cap Cq that depends on the current d-bit seed q can require extra online state. Draw a directed edge q→r for every y which extends the rule without a new error and changes q to r. In newest-first order r is y followed by the first d−1 bits of q, with g(r) equal to q's last bit. For Cq≥W define

    Dq = max over reachable r of (Cr − shortest distance from q to r).

Allow distance zero. These effective caps are the least majorant of C with Dr ≤ Dq+1 on each edge. The exact minimal state count for M raw bits and the requested seed-dependent capped length, without other constraints, is

    2^M + sum over q of (Dq−M).

For sufficiency, retain the length clipped at Dq. On a compatible edge, increment and clip to Dr. On an error the length is d. Each seed has exactly one fully matching M-bit context. For necessity take two lengths l<l' with l<Dq on that context. A path of t compatible steps to an r realizing Dq gives l+t<Cr. The other length produces a strictly larger reported value there. Hence a decoder that merges them now fails on a future input. This uses the standard distinguishability criterion for deterministic machines. For ordinary period two, seeds 01 and 10 alternate on compatible edges. Caps 5 and 8 respectively require internal caps at least 7 and 8. Static counting misses two distinctions.

[classes.py](classes.py) runs full Moore partition refinement at d=2 and W=5 over all 16 functions and 16 cap assignments using 5 and 8. In 168 of 256 cases output counts alone underestimate the minimum. The effective-cap expression matches all 256. This caveat does not apply when each requested period has a fixed cap independent of seed.

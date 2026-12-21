# Repair with five changed columns

After the parity check fixed the T^156 N example yet raised total P12 misses in both development RV32 and x86, test a minimum-support intervention under a precise linear objective. The constraint is relative to the original 14-bit long-bank XOR fold, at fixed PC, with the downstream bijection unchanged. Preserve all other tables and test all datasets from the parity pass. This follow-up is exposed and exploratory.

For the constant stream T^n N, choose n=157−2^i for i equal to 0,1,4,5,6. At the exit the word differs from the all-ones word at bit 22+i. Earlier in the same warmed episode, after j equal to 8,9,12,13,0 taken outcomes respectively, the single zero at position j prevents the K-bit match. The two words map identically because j = (22+i) mod 14. At least one column in each of five disjoint pairs must change. This lower bound is about input columns of the linear fold, not gates or physical wiring length.

Move the columns 0,8,9,12,13 in ascending order to output coordinates 2,3,4,5,6 in ascending order. No other columns change. Age differences span 0 and 8 through 13. All single-error positions below 22 lie outside that span except 10 and 11, which add marker position 29 and thus set coordinate 1. For deviations at positions 22 through 29, marker position 29 also sets coordinate 1. For earlier full matches the countdown itself differs. Hence a fixed PC cannot have a same-phase long-key collision across a warmed episode with a single terminal flip at 30 ≤ n ≤ 157 and n+1 a multiple of a period dividing 12. See [the independent review](../referee/). Different phases, multiple PCs, and learner behavior remain outside this guarantee.

Use this as the sole alternative to the parity transform. The highest fan-in stays three and all 14 output columns remain used, so both 30-to-14 folds can be implemented with 16 two-input XORs. Routing cost, the downstream index/tag logic and the timing of this additional variant are unmeasured.

## Correction after independent falsification

**The sufficiency assertion above is false.** The omitted position j=14 collides with bit 28 when n=93. The initial trial is retained as `rewire`. Before evaluating either correction, define two fixed alternatives.

* `wire6` also moves 14 to e7. This is minimal if every input bit must appear in exactly one output XOR. For at most five changes, four disjoint single conflicts take four. Resolving the double conflict at j=0 and j=14 requires changing bit 28. Consequently 14 through 21 must all stay put. They already occupy e0 through e7, leaving just six coordinates for seven independent age inputs. An age input overlapping a raw single-bit position immediately gives a conflicting constant run at the corresponding length. Two equal age columns give a collision between two full ages in the n=157 episode. This proves the one-hot lower bound.
* `mix5` changes 8,9,12,13 to e3,e4,e5,e6, respectively. Instead of moving either 0 or 14, change the column at bit 28 to e0+e7. This five-column solution requires one more input occurrence. Coordinate 1 remains outside the age span. Neither e0 nor e7 alone is in that span. No other ordinary deviation falls within it.

The independent reviewer supplied the counterexample and constructions. Each alternate hash is applied to all arms. Exposed comparisons only. No further hash selection is planned.

# Optimal repair with unchanged rows

[Pre-run decision](PLAN.md) · [General bound and proof](../independent/TAG_BOUND.md) · [Independent enumeration](../independent/SPREAD.md) · [Circuit](../tagcost/README.md) · [Static error census](../census/README.md)

There is no need to move the allocation to a different row to reach full key coverage. Keep the row of [literal](../quant/README.md). When the 32-bit window repeats at lag 12, XOR the newest bit into tag bit 0 and the third low distance bit into tag bit 1. Both changes use signals already needed by the readout. With the common address contribution removed, one check on the original row and tag fixes the distance bit. The new parity of the tag then reveals the newest bit. This separates complementary templates as well. The [implementation](patch.py) applies this on both ports. It leaves every other history untouched.

## Design rule

For an n-bit affine feature map, let a be its key rank and q its row rank. If there are t tag bits, the repair can preserve every row exactly when n ≤ q + t. A feasible repair can toggle n−a distinct tag coordinates from the same number of input coordinates. This is optimal in changed output coordinates over the full feature cube. Here n=17, q=8, t=9 and a=15. The two-XOR intervention uses all 131,072 keys at this fixed address. There is no unused tag bit that can be reclaimed for arbitrary histories.

[The design script](solve.py) constructs a repair by extending two bases. Its default column order finds template bits 0 and 1 as controls. The independent derivation for the tested RTL chose template bit 0 and distance bit 2. The script verifies both and [checks](matrices.csv) 369,320 matrices and row/tag partitions through four inputs and outputs. Changing the feature order can change the choice. This algebra gives no rule for which equal-rank circuit performs best online.

## Measurements

[Original 45](old45_summary.csv) · [Next nine](new9_summary.csv) · [Last eight](confirmation_summary.csv)

In the full-loop configuration, the two-tag version differs from Complete on half of the eligible feature pairs. On the final eight it takes 0.03152% more cycles than literal and 0.02968% more than Complete. It takes 0.01365% more than the full-loop raw benchmark despite saving nine errors. Changing only tags can change allocation and future accesses. Row preservation for equal lookup inputs does not imply preservation along the executed path. These exploratory runs supply a counterexample to using coverage alone to choose a repair.

## Reproduction

Use the same absolute scratch and input paths as [the fixed control](../threshold/README.md) with a fresh PACK directory. The comparison reads archived [spread and complete results](../spread/README.md) too.

```sh
set -eo pipefail
python3 -B solve.py | cmp - matrices.csv
bash run.sh "$Z/tag" "$BATCH" "$NINE" "$FINAL"
for g in old45 new9 confirmation;do
    python3 -B compare.py "$g" pack "$Z/tag" "$PACK"
    for k in results summary;do python3 -B compare.py "$g" "$k" | cmp - "${g}_$k.csv";done
done
```

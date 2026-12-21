# Using the 32-bit bank's full row and tag

**At a fixed PC, Complete distinguishes every one of the 131,072 eligible template and distance pairs.** Spread distinguishes all distances but still merges complementary templates. Relative to the raw serial logic, Complete after one drive-strength correction increases mapped area by **15.45%** and the longest grouped path by **80.89%**. Relative to Literal it uses 3.40% less area and has 5.94% greater grouped delay.

| Static build | Cells | Area, µm² | ABC, ps | Grouped read, ps | Grouped training, ps | Updated state, ps |
|---|---:|---:|---:|---:|---:|---:|
| Raw | 1,026 | 1,706.124 | 557.27 | 606.29 | 558.67 | 422.81 |
| Fixed mask | 1,295 | 1,759.590 | 662.27 | 700.13 | 706.72 | 487.46 |
| Literal bit 31 | 1,481 | 2,039.156 | 966.27 | 1,035.16 | 1,025.24 | 565.06 |
| Spread | 1,411 | 1,946.588 | 999.92 | 1,036.92 | 983.90 | 592.05 |
| Complete, one overloaded net | 1,426 | 1,968.666 | 1,057.30 | 1,096.69 | 1,041.77 | 584.61 |
| Complete, resized | 1,426 | 1,969.730 | — | 1,096.69 | 1,004.01 | 584.61 |

[Maps](cost.csv) · [Grouped results](summary.csv) · [All paths](paths.csv) · [Load correction](repair.csv) · [Key counts](family.csv) · [SAT logs](proof.log.gz)

## The two changes

Both variants store the original 64 bits. The live and saved histories, advance, redirect, training reconstruction and four other banks remain raw. Only the 32-bit bank uses an adjusted view on both ports. With bit 0 newest, let n be the first position j from 12 to 63 where x[j] differs from x[j−12], or 64 if no mismatch occurs. The bank keeps its normal keys for n below 32. For n ≥ 32 the template s is x[11:0] and d = 63 − min(n,63). Every s and d is realizable as a binary input. Repeat the template through position 62 for d zero, or through position 62−d and invert the next bit for d above zero.

The [Literal readout](../quantcost/README.md) XORs the high byte with 0x60 + d. [Spread](spread.svh) moves only d[2] from 26 to 31, leaving bit 26 literal. The resulting high-byte XOR mask in descending order is `{d[2],2'b11,d[4:3],1'b0,d[1:0]}`. The [Complete addition](complete.svh) XORs bit 0 of the final nine-bit tag with `(x[31:12] == x[19:0]) & x[0]` using the unmodified input. The row stays identical to Spread.

## Exact domain of separation

| Mode | Distinct keys | Eligible pairs per key | Keys also used by nonmatching words | Keys exclusive to eligible pairs |
|---|---:|---:|---:|---:|
| Raw | 2,048 | 64 | 2,048 | 0 |
| Fixed mask | 2,048 | 64 | 2,048 | 0 |
| Literal | 32,768 | 4 | 32,768 | 0 |
| Spread | 65,536 | 2 | 65,536 | 0 |
| Complete | 131,072 | 1 | 65,536 | 65,536 |

At fixed PC, XORing any two eligible keys cancels the address and the constant 0x60. The remaining XOR depends linearly on the differences in s and d. The [difference proof](family.sv) establishes that Spread gives equal keys exactly when the two distances agree and the templates are equal or complementary. Complementing the template toggles its newest bit. Complete thus distinguishes the remaining pair. This argument covers the full 17-bit row/tag key. Each row still has only one stored tag in this bank, so different keys with the same row can evict one another.

The [independent enumeration](family.py) uses PC zero. Any other fixed PC adds a common XOR. The native tag XOR-folds the cyclic adjacent differences of the history. These differences have even parity, since every input bit appears twice. Closing the 32 individual bit contributions under XOR yields 65,536 native keys, the entire even-tag-parity half at PC zero. Each has 65,536 preimages among all 32-bit words. Removing the 4,096 eligible raw words removes two preimages at each of 2,048 keys. Every native key remains reachable by nonmatching words. Complete gives the opposite tag parity to the half of eligible inputs with s[0] set. This exclusivity is local to one PC. The counts exclude reachability frequencies, cross-PC interference, training policy and other history banks. They establish no direction or performance advantage.

## Timing scope and the overloaded net

The [mapping flow](flow.py) repeats all seven [prior controls](../thresholdcost/README.md) with byte-identical gate netlists and timing tables. It maps control, both PCs, two-append recovery, training reconstruction, all five folded read and write key pairs, and the updated word. ABC uses the pinned typical Nangate45 library, BUF_X1 input driver and 4 fF output loads. The [grouped estimator](../encoding/paths.py) starts with a 10 ps input transition and propagates maximum slew and arrival separately. The maps omit memory arrays, predictor selection, clock paths, placement and wiring. They give no core clock guarantee.

The [original map](map.log.gz) for Complete has one overloaded net, with eight sinks totaling 13.245649 fF on NOR4_X1 rated at 10.4713 fF. The corresponding grouped estimate extrapolates beyond a table limit. The [repair](repair.py) changes that one cell to NOR4_X2, rated at 20.9045 fF, and reruns all load and grouped path calculations including the changed upstream loads. [Yosys](repair.log.gz) and LEF dimensions agree on 1.064 µm² added area. All grouped timing values are within the library tables after resizing. Only the packet-control and saved-history maxima to the 32-bit training keys change. The worst read path still runs from ctl[12] to read_keys[65]. No second ABC optimization is applied after the change, so its ABC delay is blank. The original and corrected results are labeled `complete` and `resized` in the files.

## Reproduction

The [offline check](verify.py) validates ten gate-equivalence proofs and four further SAT queries. The [direct query](direct.sv) compares the view against [independent mask wiring](replace.svh) and an [independent suffix scan](../quantcost/oracle.svh). The [full output check](check.sv) covers all 210 binary inputs, raw recovery and training, the modified key pair and the untouched banks. The [simulator check](compare.sv) compares both mapped variants against the [patched function and bank loops](../spread/patch.py) with the Complete selector free. The fourth query is the difference proof above. The checks assume local mode selected with raw updates and exclude plusarg decoding, loop guards and full-core wiring. Unused library models produce reset and latch warnings. All instantiated cells are combinational.

Run here with assertions enabled. Fresh mapping requires Python 3.12, YoWASP Yosys 0.72 and SOOM set to the checkout at e680967754fc79d727e9919011e5cdcaee2cdb25. Scratch builds fetch the pinned cells.lib and cells.lef if absent and compare all generated tables and [digests](digests.txt).

```sh
python3 -B verify.py
src=$PWD
work=$(mktemp -d)
cd "$work"
bash "$src/run.sh" "$SOOM"
```

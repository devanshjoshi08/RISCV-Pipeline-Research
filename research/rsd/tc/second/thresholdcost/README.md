# Cost of a fixed remap at the 32-bit bank

The fixed remap adds **3.13% cell area** and **16.56% maximum grouped delay** relative to the raw serial slice. Relative to the literal-bit-31 readout it saves 13.71% area and 31.73% maximum grouped delay. The grouped training path rises 26.50% from raw, and the grouped read path rises 15.48%.

| Static build | Cells | Area, µm² | ABC, ps | Grouped read, ps | Grouped training, ps | Updated state, ps |
|---|---:|---:|---:|---:|---:|---:|
| Raw | 1,026 | 1,706.124 | 557.27 | 606.29 | 558.67 | 422.81 |
| Fixed remap | 1,295 | 1,759.590 | 662.27 | 700.13 | 706.72 | 487.46 |
| Literal bit 31 | 1,481 | 2,039.156 | 966.27 | 1,035.16 | 1,025.24 | 565.06 |
| Quantized | 1,529 | 2,110.444 | 796.35 | 848.18 | 855.39 | 534.16 |
| Projection | 1,467 | 1,978.774 | 1,021.40 | 1,071.24 | 1,070.79 | 565.34 |

[Area and ABC endpoints](cost.csv) · [Grouped maxima](summary.csv) · [All paths](paths.csv) · [Mapping log](map.log.gz) · [Proof log](proof.log.gz)

## What the control tests

The [fixed remap](threshold.svh) leaves the raw 64-bit word and every checkpoint intact. It changes only the read and training keys of the 32-bit TAGE bank. If `h[31:12] == h[19:0]`, XOR the input word with `0x60000000`. Otherwise use the unmodified word. The output depends exclusively on bits 31 through 0. It cannot distinguish two histories with the same 32 newest bits.

Let n be the first position j from 12 through 63 where h[j] differs from h[j−12], or 64 for a full match. The control and [literal-bit-31 readout](../quantcost/README.md) agree exactly for n below 32 or at least 63. Between 32 and 62 the literal readout also XORs bits 28 through 24 with 63−n. A comparison with this control isolates the use of that distance term. Changes in predictor performance may reflect a different distribution of aliases.

Each of the 4,096 possible 12-bit seeds determines a unique 32-bit matching word. Inverting bits 29 and 30 breaks the match and the resulting word maps to itself. The control therefore merges exactly 4,096 disjoint pairs of 32-bit inputs before hashing. For example, zero and 0x60000000 both produce 0x60000000. The 64-bit bank still sees the original words.

On a match the native eight-bit row index changes by XOR 0x60. Adjacent differences change only at positions 28 and 30, so the nine-bit tag changes by XOR 0x00a. These deltas hold for all PCs. This control has no stored age or access to any older bits in its 32-bit view.

## Scope of timing estimates

The [flow](flow.py) uses the earlier [mapping code](../quantcost/build.py) with one additional static variant. Its controller is fixed to raw at elaboration. The slice includes both PCs, packet and redirect controls, ordinary advance, two-append recovery, training history reconstruction, all five read and training key pairs and updated history. The six prior maps reproduce byte-identical gate netlists, areas and all 402 grouped path rows. Independent optimization changes buffering and cell choices even where truth tables agree.

ABC uses the pinned typical Nangate45 library, BUF_X1 driver and 4 fF loads. The fixed remap's ABC estimate is 18.84% above raw, from ctl[15] to read_keys[60]. The [grouped estimator](../encoding/paths.py) uses 10 ps input transition at the driver, propagating maximum slew and arrival separately. Its longest path runs from ctl[13] to write_keys[62]. No overload or extrapolation was flagged. The maps exclude table storage, predictor selection, clock paths, placement and wiring. Neither estimate determines core frequency.

## Checks

The [checker](verify.py) verifies the logs, original map hashes, path summaries, simulator patch and all 4,096 alias pairs. Seven SAT queries compare the static RTL and mapped combinational gates. A [direct query](direct.sv) uses an independent suffix scan to verify the view and the [simulator function](../threshold/patch.py), including the local-mode sentinel. It also varies the upper half independently. A [mapped query](check.sv) checks the 64-bit raw advance and recovery, both 32-bit key pairs and all untouched keys with 210 arbitrary binary inputs. Library warnings include unused sequential models. Every instantiated cell is combinational. The simulator extraction assumes local mode active, with its two call sites checked syntactically. It omits plusarg decoding, loop guards and full-core integration.

Run the offline test here with assertions enabled. For a fresh run use Python 3.12, YoWASP Yosys 0.72 and SoomRV at e680967754fc79d727e9919011e5cdcaee2cdb25. Set SOOM to the checkout. The mapping script fetches the pinned library and LEF into scratch when absent and compares the regenerated [digests](digests.txt) and tables.

```sh
python3 -B verify.py
src=$PWD
work=$(mktemp -d)
cd "$work"
bash "$src/run.sh" "$SOOM"
```

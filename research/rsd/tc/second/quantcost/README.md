# Two raw-history 32-bit TAGE readouts

**Quantization cuts estimated delay and increases mapped area relative to projection.** For the complete serial slice, ABC delay drops 22.03% and cell area grows 6.65%. Relative to raw the quantized slice is 23.70% larger, with 41.09% greater maximum grouped delay. Removing the partial marker alone reduces ABC delay by 5.40% and increases area by 3.05% relative to projection.

| Static build | Cells | Area, µm² | ABC, ps | Grouped read, ps | Grouped training, ps | Updated state, ps |
|---|---:|---:|---:|---:|---:|---:|
| Raw | 1,026 | 1,706.124 | 557.27 | 606.29 | 558.67 | 422.81 |
| Projection | 1,467 | 1,978.774 | 1,021.40 | 1,071.24 | 1,070.79 | 565.34 |
| Literal bit 31 | 1,481 | 2,039.156 | 966.27 | 1,035.16 | 1,025.24 | 565.06 |
| Quantized | 1,529 | 2,110.444 | 796.35 | 848.18 | 855.39 | 534.16 |
| Joint, serial | 2,204 | 2,921.478 | 1,618.02 | 1,681.90 | 1,237.80 | 1,301.99 |

[Cost and ABC endpoints](cost.csv) · [Grouped summary](summary.csv) · [All paths](paths.csv) · [Suffix masks](masks.csv) · [Mapping log](map.log.gz)

## Readout definition

Both candidates use the original raw update on every ordinary advance, redirect, two-append repair and training history reconstruction. They store the unmodified 64-bit word. Both read and write apply the same [32-bit view](views.svh) only at the 32-history bank. Other banks and checkpoint capacity stay unchanged.

Let x[0] be newest and n be the first index j in 12…63 where x[j] differs from x[j−12], or 64 if no such index exists. The [independent oracle](oracle.svh) scans in reverse index order to obtain the smallest mismatch. Both views start with x[31:0].

* **Literal bit 31.** Preserve bit 31 in every case. If n ≥ 32, XOR positions 30…24 with 159 − min(n,63). Positions 23…0 stay literal. Implementation uses the [projection](../encoding/project.svh) with input bit 63 forced to the complement of x[3], disabling the long-state indication. Restoring x[31] removes the partial marker. There are 33 distinct high-byte XOR masks, including zero.
* **Quantized.** For i from 0 through 7, invert bit 24+i if n ≥ 33+4i. A direct equality comparison between x[32+4i:12] and x[20+4i:0] implements each threshold. The nine hexadecimal masks are 00, 01, 03, 07, 0f, 1f, 3f, 7f and ff. The first inversion occurs at n=33 and the last at n=61. This readout does not need bits 63…61. It leaves positions 23…0 literal.

Neither readout is injective. With upper bits zero, histories zero and 0x60000000 both produce 0x60000000 in the literal-bit-31 view. Zero and 0xff000000 both produce 0xff000000 in the quantized view. These [checked examples](direct.sv) collide before the 32-bit bank hash. The 64-bit bank still receives the distinct original words. The lookup views cannot substitute for stored state.

## Timing boundary

All four previous [serial maps](../encoding/cost.csv) and their [individual grouped paths](../encoding/paths.csv) reproduce exactly, including the long-only build in the CSV files. The new layouts of Boolean logic start from the same [extracted controller and banks](../encoding/extract.py) with MODE fixed to zero at elaboration. Both new circuits use the original controller source unchanged and substitute only the two short-bank view expressions. The [joint comparison](../encoding/README.md) uses the serial implementation. Its controller also encodes long history.

The complete mapped logic includes control, all five folded row and tag pairs in both directions, and the 64-bit updated state. It excludes memory arrays, TAGE selection, clock paths, placement and interconnect. Each design is independently optimized. Changed fanout and buffering can alter updated-state delays even when its truth table is identical. Smaller expressions need not map to fewer gates.

ABC uses the same pinned typical Nangate45 library, BUF_X1 input driver and 4 fF output loads. The [grouped path estimator](../encoding/paths.py) propagates maximum slew and arrival separately with 10 ps transition at each input driver. No signal exceeded the covered table ranges in these estimates. Both new ABC maximum paths run from ctl[12] to a training key. Under grouped analysis the literal case peaks on read, the quantized case on training. These estimates do not establish an achievable core clock.

## Validation and reproduction

[Six gate comparisons](proof.log.gz) exhaustively check each mapped result against its own static RTL. Two further SAT queries check the [32-bit views](direct.sv) before folding and [all mapped outputs](check.sv) after folding. The latter has 210 arbitrary binary inputs. It reconstructs raw advance, recovery and training independently, checks both 32-bit keys by whole-byte and nine-bit folding, checks unchanged remaining keys against mapped raw and compares the updated word in all three modes. All instantiated cells are combinational. Latch and reset warnings arise from unused library models.

A [ninth query](patch.log.gz) [extracts](patch_miter.py) the readout produced by the [simulator patch](../quant/patch.py) in a scratch copy, verifies the sentinel call sites and checks the function for all 64 input bits and either quantization selection. This assumes local mode enabled. These two-state checks exclude simulator switch decoding, full-core wiring, predictor accuracy and timing closure.

Run here with Python 3.12. The first command checks the saved tables, proofs and serial controls offline. The scratch build uses YoWASP Yosys 0.72 and the original SoomRV checkout at e680967754fc79d727e9919011e5cdcaee2cdb25. It checks the [generated hashes](digests.txt) and all reported tables. The pinned cells.lib and cells.lef are fetched into scratch if absent.

```sh
python3 -B report.py
src=$PWD
work=$(mktemp -d)
cd "$work"
bash "$src/run.sh" "$SOOM"
```

# SoomRV history and hash checks

The [pinned SoomRV configuration](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/Config.sv#L6-L12)
has one 64-bit history word. A bimodal predictor and five tagged
banks use 0, 4, 8, 16, 32 and 64 history bits. The experiments keep
the logical predictor storage and checkpoint width fixed. This does
not equalize logic depth. In the matched combinational experiment,
deriving a 32-bit code on the read path makes Joint the slowest map.
The three fixed folds cost much less delay in this slice.

## Integration and invariants

Use [the study build](../core/build.sh) for the full processor. In
a disposable checkout apply [patch.py](patch.py) with the checkout root
as its argument. It embeds [tc_step64](append.svh) and changes exactly
five appends. The optional [second pass](patch_short.py) embeds
[tc_project32](project.svh) on both hashing ports. The projection
control in [control.py](../core/control.py) follows both. No source
changes are needed in the original checkout. Under Verilator, supply
one bare flag after the program arguments. The flags select a single
constant mode for the run. They use prefix matching, so omit a flag
to disable it. Outside Verilator each installed encoding stage defaults
to enabled. All hardware costs below use separate fixed configurations.

| Mode | Flag | Stored word | 32-bit bank | 64-bit bank |
|---|---|---|---|---|
| Raw | none | Raw | Raw | Raw |
| Long | `+tc_p12` | W64, K56 | Raw | Encoded |
| Joint | `+tc_short` | W64, K56 | W32, K24 | Encoded |
| Projection | `+tc_local` | Raw | W32, K24 clipped at 63 | Raw |

For a stream padded with zeros before reset, L is the first position
at or above 12 that differs from the bit 12 places newer. Bit zero
is newest. The [single-template contract](../../theory/README.md)
gives a cap of 191 at W64 and 159 at W32. When L < K the stored word is
literal. For K ≤ L < W only the oldest bit is replaced by a marker
that contradicts the repeating template. For L ≥ W the oldest bit
agrees with the template and the seven preceding positions are XORed
with cap minus capped L. Thus the newest 63 bits and the saturated
length are always recoverable from the long word. Zero denotes an
already saturated zero stream.

The Joint view recovers the short countdown directly. At L ≥ 64
subtract 32 from the long countdown, saturating at zero. For lengths
32 through 63 use a priority encoder on the first offset-12 mismatch
in positions 32 through 62, with 63 as sentinel. The independent
Projection arm forces only the view's high input bit to contradict the
template. Its countdown for L ≥ 32 is 159 − min(L,63). Consequently
a zero stream projects to 0x60000000. At the same PC its row and tag
differ from Joint by XOR 0x60 and 0x00a respectively. This includes a
cold-start change. At equal input streams Joint and Projection have
the same 32-bit view through L=63. They also differ in the long bank
once the long encoding changes a bit.

## What the integration preserves

* [BranchPredictor](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchPredictor.sv#L43-L72)
  saves the pre-append word, earlier prediction metadata and provider
  in 32 fetch-ID slots. The saved history payload remains 2,048 bits.
  These are packet checkpoints, separate from the current register.
* [Lookup and restore](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchPredictor.sv#L207-L248)
  append on a valid target-bearing regular prediction. Direction-only
  predictions are excluded here. Recovery takes priority. It can append
  an earlier packet prediction and then apply one WRITE or APPEND.
  These actions are mutually exclusive. The earlier recovery condition
  lacks the regular-branch qualifier present in the training condition.
  The patches retain this asymmetry. The proof is about the events
  supplied to the updater. It cannot establish that this is exactly
  the retired conditional stream.
* [Training](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchPredictor.sv#L250-L318)
  uses a queued update and a shared checkpoint read. Redirects have
  priority. The update hashes the saved fetch PC and a reconstructed
  word. An earlier regular prediction is restored if its offset precedes
  the serviced branch. The table can therefore observe stale prediction
  metadata. The patch preserves upstream arbitration, timing and offset
  tests. It makes no change to queue capacity, collision handling or
  incomplete training at termination.
* [TagePredictor](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/TagePredictor.sv#L53-L82)
  XORs three whole PC bytes and folds history by eight for its 256
  rows. The nine tag bits fold adjacent history differences with
  wraparound at each bank length. The [compatibility adapter](../core/adapter.py)
  makes the per-iteration width initialization automatic. The isolated
  slice expands the same width expression explicitly. At fixed PC and
  lower bits, changing the high byte gives 256 distinct rows and 256
  distinct tags at both W32 and W64. Other contexts can alias. [Tag
  comparisons](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/TageTable.sv#L49-L91)
  have no separate valid bit. A zero tag can hit a cleared slot.
  Projection cannot directly change a 64-bit key for fixed history,
  PC and controls. Changed predictions can still alter future streams,
  allocation and training.

## Combinational cost

[The extraction](extract.py) copies four pinned source files into scratch,
applies the patches and takes the recovery, prediction, training and
hash expressions. It supplies two PCs, current and saved history, packet
controls, prediction flags and branch outcomes as inputs. Outputs are
the word presented at lookup and both sets of five row/tag pairs.
[Fixed folds](folds.py) replace only the upper byte of the 32-bit view
on both ports, using [the agreed column order](../fold/columns.json).
Stride selects positions 24, 29, 34, 39, 44, 49, 54 and 59. Code and
Shuffled each have four nine-input and four ten-input parity trees.
All three use the native raw recurrence.

| Fixed design | µm² | ABC ps | Current word to read keys ps | Predicted bit to read keys ps | Saved word to read keys ps | All training ps | Worst ps |
|---|---:|---:|---:|---:|---:|---:|---:|
| Raw | 1,706.124 | 557 | 398 | 391 | 489 | 559 | 606 |
| Long | 2,429.112 | 1,327 | 848 | 523 | 1,368 | 706 | 1,368 |
| Joint | 2,921.478 | 1,618 | 1,183 | 795 | 1,682 | 1,238 | 1,682 |
| Projection | 1,978.774 | 1,021 | 857 | 546 | 980 | 1,071 | 1,071 |
| Stride | 1,599.990 | 591 | 443 | 439 | 524 | 593 | 639 |
| Code | 1,883.812 | 633 | 449 | 444 | 549 | 622 | 677 |
| Shuffled | 1,950.046 | 627 | 437 | 421 | 541 | 611 | 671 |

[Summary](summary.csv) · [Mapped counts and endpoints](cost.csv) ·
[Source and destination groups](paths.csv) · [ABC log](map.log.gz)

These are independent Yosys/ABC maps with no wire loads, typical
Nangate45 cells, BUF_X1 source and 4 fF per output. LEF dimensions
cross-check area. All timing columns after ABC use a [Liberty traversal](paths.py)
including explicit external BUF_X1 drivers with 10 ps transitions.
Area excludes these test drivers. Worst slew and arrival propagate
independently by input group and polarity. There were no observed
capacitance excesses or out-of-grid interpolations. Separate maps may
resize, share, or rebalance logic differently. Stride's smaller area
cannot be credited solely to selecting different wires.

The estimates exclude arrays, provider selection, branch resolution,
clocking, enable generation outside the slice, physical routes and
checkpoint placement. Inputs arrive together. No false-path analysis
was performed. The serial WRITE and APPEND conditions can produce a
pessimistic structural path even though both cannot fire together.
These are neither integrated clock periods nor cycle-count corrections.

## Verification and reproduction

[The stream miter](invariant.sv) checks reset, reconstruction, clipped
lengths and next encoding for arbitrary 191-bit past and either new
outcome. [Hash checks](hash_miter.sv) and [fold checks](fold_miter.sv)
check unchanged banks and state on both ports over all 210 input
bits. [A separate check](instrument.py) proves the actual runtime
fold selector equivalent to the three static functions and identity
for all 64-bit words. [Mapped equivalence](gates.py) checks all seven
slices and the standalone append and projection circuits. See the
[proof log](proof.log.gz) and [gate log](gates.log.gz).

The [integer model](checker.cpp) scans full stream witnesses. It tests
8,913 vectors across four modes, including 1,084 two-append recoveries.
[The fold oracle](fold_vectors.py) accumulates individual columns and
checks 1,179 vectors per fold including every single-bit basis vector
on both ports. [Icarus](check.sv) compares [all variants](fold_check.sv)
on both RTL and mapped gates. Icarus 13 aborted on indexed XOR compound
assignment, so its generated RTL expands the four assignments to
ordinary XOR assignments. Yosys retains the native operators. These
tests cover combinational behavior, leaving full pipeline validation
to the separate core harness.

Use a fresh scratch directory and the [pinned YoWASP setup](../../../synthesis/README.md)
with Python 3.12, Icarus 13 and C++17. Set YOSYS to the executable when
needed. A clean checkout at e680967754fc79d727e9919011e5cdcaee2cdb25
supplies the read-only reference. The scripts download and verify the
same Liberty and LEF used in the earlier mapping, or accept exact copies
as cells.lib and cells.lef in scratch.

```bash
src=$PWD
work=$(mktemp -d)
cd "$work"
bash "$src/run.sh" /absolute/path/to/soom
for f in cost.csv paths.csv summary.csv evidence.txt; do cmp "$src/$f" "$f"; done
```

[Evidence](evidence.txt) includes the checks, masks and scratch digests.
Avoid using successful simulation of the small slice as evidence for
full-core simulator compatibility.

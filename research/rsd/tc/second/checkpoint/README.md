# Storage cost of a second history counter

**The seven-bit counter saves 246.582 µm² in the parallel combinational logic and costs 2,008.034 µm² in separately mapped sequential blocks.** With an 80→87-bit backup record and a 64→71-bit live word the estimated increase is 1,761.452 µm², or 6.99% of the three-block joint baseline. This is a pre-layout sum. Neither TAGE arrays nor the remaining predictor or processor are in its denominator.

| Static option | Backup file µm² | Live µm² | [Logic](../parallel/summary.csv) µm² | Sum µm² | Physical FFs |
|---|---:|---:|---:|---:|---:|
| Raw | 22,045.016 | 537.320 | 1,364.314 | 23,946.650 | 2,704 |
| Long | 22,045.016 | 537.320 | 1,905.890 | 24,488.226 | 2,704 |
| Joint | 22,045.016 | 537.320 | 2,626.750 | 25,209.086 | 2,704 |
| Extra counter, widened | 23,950.640 | 639.730 | 2,380.168 | 26,970.538 | 2,942 |
| Extra counter, separate file and live register | 24,013.948 | 603.022 | 2,380.168 | 26,997.138 | 2,942 |

[Area](area.csv) · [Cell counts](cells.csv) · [Separated totals](totals.csv) · [Paths](paths.csv) · [Mapping log](map.log.gz)

## Logical versus physical storage

The [configuration](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/Config.sv#L10-L17) and [type declarations](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/Include.sv#L6-L14) give 64 history bits, 32 fetch IDs and a three-bit packet offset. [BPBackup](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/Include.sv#L467-L478) adds 16 bits for TAGE ID (4), alternate prediction (1), return index (5), regular branch (1), prediction direction (1), packet offset (3) and validity (1). [BranchPredictor](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchPredictor.sv#L44-L71) saves the current history, before advancing, in a 32-row 1R1W file. [Redirects take read priority](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchPredictor.sv#L300-L318) over queued training.

The extra logical state is 32 × 7 = 224 checkpoint bits plus seven live bits, 231 total. The [original RegFileRTL.sv](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/RegFileRTL.sv) samples the selected row at a rising edge. A concurrent write to that row yields its **old** data when DEBUG is off. The DEBUG build flags concurrent same-row access by default. The memory has no reset. A disabled read assigns X, allowing synthesis to omit the read-enable gate. The mapped design unconditionally registers the selected row. These output FFs add seven physical bits in this implementation, giving **238 additional FFs** including live state. Their summed clock input capacitance is 226.017 fF before clock distribution.

The [live wrapper](live.sv) uses synchronous zero reset, then loads updated when PC-valid or recovery-valid is asserted. This exploits the [existing priority](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchPredictor.sv#L233-L241) that selects recovery for lookup and the [clocked assignments](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchPredictor.sv#L331-L355). It assumes the extra counter travels with its corresponding state at every save and restore and initializes to zero. No extra read port, queue or bypass is introduced.

## Cost by function

One Nangate45 DFF_X1 occupies 4.522 µm². Bare 231-FF and 238-FF estimates are 1,044.582 and 1,076.236 µm², respectively. The independent 32×7 file uses 231 FFs including read output. Its complete cost is 1,968.932 µm², or 8.790 µm² per stored row bit. Widening the actual file costs 1,905.624 µm², or 8.507 µm² per added row bit including access logic. A seven-bit standalone live register with reset and load control adds 65.702 µm². Widening the existing live register costs 102.410 µm² because ABC chooses different gates and drive strengths.

| Change | FFs µm² | Write decode and buffers µm² | Write data and hold µm² | Read selection µm² | File total µm² |
|---|---:|---:|---:|---:|---:|
| New 32×7 | 1,044.582 | 56.392 | 433.846 | 434.112 | 1,968.932 |
| History alone 64→71 | 1,044.582 | −25.802 | 433.846 | 376.390 | 1,829.016 |
| BPBackup 80→87 | 1,044.582 | −5.320 | 433.846 | 432.516 | 1,905.624 |

The 32×7 RTL expands to 224 enabled storage FFs, seven output FFs and 217 two-input read muxes before mapping. ABC may use compound gates. The [report](report.py) classifies all gates driving read-output D as read selection. Gates feeding row D with only write-address and enable inputs count as decode. Remaining row-input gates count as write and hold. Remapping can decrease a component even as total area grows. A macro file, spare bits in a compiler width or a different read collision contract can change this trade-off. Under the same live mapping the incremental file budget to erase the logic saving is only 144.172 µm².

## Timing boundary and QA

The [parallel estimate](../parallel/summary.csv) improves ABC logic delay from 834.11 to 762.39 ps and maximum grouped delay from 904.50 to 788.86 ps. The backup file ABC delay goes from 338.99 to 349.95 ps. The **registered** file read separates its mux delay from the next cycle's history use. Adding these delays would cross a clock boundary. A full path study still needs actual loads on file output and live state, controls, key consumers, feedback setup, skew and wires.

| Ideal-wire Nangate typical estimate, ps | 32×7 | 32×80 | 32×87 |
|---|---:|---:|---:|
| Read address to read register, including setup | 349.66 | 396.68 | 412.88 |
| Row CK through read logic to register, including setup | 344.05 | 349.26 | 355.17 |
| Write address to row, including setup | 326.07 | 385.82 | 391.53 |
| Write enable to row, including setup | 303.40 | 381.68 | 393.52 |
| Read register CK to 4 fF port | 94.17 | 94.17 | 94.17 |

The independent [Liberty-table calculation](report.py) uses 10 ps transition entering BUF_X1 on each external data input and a 10 ps ideal clock transition at every FF. It includes loaded clock-to-Q and setup when applicable. It propagates maximum arrival and slew separately per polarity and source group using [the existing table reader](../../../synthesis/timing.py). No inspected signal exceeded the tabulated load or slew range. Clock distribution, hold, uncertainty, interconnect, power and real placement are excluded. The prior [physical flow](../../physical/REPRODUCE.md) used Linux x86-64 OpenROAD in a container. Only those Linux binaries were found here. The Docker socket was absent and no native OpenROAD or compatible active runtime was available. No service was started. The earlier RSD layout cannot supply SoomRV timing.

The [SAT check](prove.py) cuts each mapped DFF at its Q and D pins, identifies each word by its surviving net alias and proves the full transition from arbitrary binary state. All five file widths and all three live widths passed [proof](proof.log.gz). Unused complementary outputs, common clock, direct registered read outputs and unused read enable are checked structurally. The [simulation](compare.sv) initializes all 32 rows, compares the original RTL and mapped gates against an independent scoreboard over 4,096 address and enable combinations per width and verifies disabled-read X only on the RTL. [All five passed](compare.txt), including 32 simultaneous same-row read and write cases per width. These checks do not prove upstream validity, recovery arbitration or end-to-end predictor behavior.

## Reproduction

Use Python 3.12, YoWASP Yosys 0.72 and Icarus 13. The checkout must be SoomRV e680967754fc79d727e9919011e5cdcaee2cdb25. [Source and library hashes](digests.txt) guard reproducibility. The [mapping script](measure.py) accepts cached cells.lib and cells.lef in scratch or retrieves the pinned library files. Run in this directory. The first command checks saved evidence offline. The last command repeats mapping, SAT, simulation, path analysis and cross-checks all digests and CSV files.

```sh
python3 -B verify.py
src=$PWD
work=$(mktemp -d)
cd "$work"
bash "$src/run.sh" "$SOOM"
```

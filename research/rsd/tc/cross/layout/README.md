# Routed timing of the SoomRV history and tag logic

**Literal increased the longest nominal setup requirement on all three pin plans. Q's effect on the longest path varied with placement.** Each of Q's modified banks took longer to read in every matched layout. The longest path in two of the Q layouts ended in the unmodified 64-bit bank. There is no consistent clock improvement here.

The table uses timing after detailed routing and OpenRCX extraction. The setup equivalent is the 1,800 ps period minus worst setup slack, including both clock paths, uncertainty and the receiving flop's setup. Positive deltas mean a longer required period in this slice.

| Pin plan | Raw, ps | Literal, ps | Literal vs Raw | Q, ps | Q vs Raw |
|---|---:|---:|---:|---:|---:|
| 314 | 1,067.093 | 1,384.360 | +29.732% | 1,075.436 | +0.782% |
| 315 | 1,072.393 | 1,429.722 | +33.321% | 1,140.547 | +6.355% |
| 316 | 1,062.539 | 1,410.065 | +32.707% | 1,050.576 | −1.126% |
| Geometric mean of paired ratios | | | +31.911% | | +1.955% |

These three pin plans test sensitivity to boundary placement. They provide no statistical estimate of process variation. The comparisons with Literal motivated the initial layouts. Q was added afterward on the first plan and extended to both alternate plans when its nominal contrast appeared small.

[Paired timing](paired.csv) · [All timing views](summary.csv) · [Endpoints by path group](paths.csv) · [Logic maps](logic.csv) · [Areas and routing](physical.csv) · [Geometry checks](geometry.csv) · [Archived logs and netlists](reports.json.xz)

## Areas and logic

The common die is 116 × 116 µm with 11,112.15 µm² of core rows. The areas here are sums of cell areas, with no die shrink attributed to any variant. Each slice has 483 DFF_X1 cells, occupying 2,184.13 µm².

| Design | Logic cells | Logic area, µm² | ABC, ps | With boundary before placement, µm² | After CTS and routing, µm² | Detailed wire, mm |
|---|---:|---:|---:|---:|---:|---:|
| Raw | 1,026 | 1,706.124 | 557.27 | 4,366.656 | 4,474.65–4,479.97 | 45.79–46.62 |
| Literal | 1,481 | 2,039.156 | 966.27 | 4,699.688 | 4,836.94–4,842.53 | 53.03–54.01 |
| Q | 1,142 | 1,680.588 | 625.00 | 4,341.120 | 4,462.95–4,466.41 | 47.29–48.20 |

Before adding the common boundary, [the mapping](maps.py) reproduces all six prior [serial maps](../../second/quantcost/README.md) and their grouped timing paths. Raw uses the native 64-bit history and all five native hashes. Literal changes only the 32-bit view. Q is the [adjacent-window rule](../window/PLAN.md) on raw. For W = 4, 8 and 16, the two newest W-bit windows are compared. Equality toggles row bit 7 and tag bit 8 in that bank. Both ports use the same rule. The mapping checks these six expressions against the [simulator patch](../window/patch.py) and statically specializes window mode 1. There is no combined variant here.

The three designs are optimized independently. Q adds 116 logic cells and 12.15% ABC delay relative to Raw. Differences in cell sizing and buffering yield 1.50% less mapped area. With the full boundary, Q's routed cell area is 0.24–0.30% smaller and its detailed signal and clock wirelength is 3.21–4.35% greater. Literal's routed cell area increases by 8.04–8.19%. The wirelength is the sum of OpenROAD's reported detailed lengths by layer. Its global estimate uses a different reporting method.

## Slice boundary

The [structural wrapper](slice.py) attaches one common set of register and comparison logic to the pre-mapped combinational netlists. The raw feedback word advances or holds, clears on synchronous reset, and uses recovered history on redirection. The controller includes an earlier branch in the packet, the second repair append and reconstruction for training. Only bits 0 through 23 of each 31-bit input address reach the native hash. The unused upper bits are omitted.

| Registers | Count | Function |
|---|---:|---|
| H and Capture | 128 | Live history and an unconditional sample of the previous word |
| Saved | 64 | Restored word supplied externally |
| ReadPC, WritePC, Ctl, Enable, Reset | 70 | Launch registers for the two address fragments, controls, fetch valid and reset |
| R and W | 125 | Capture five 8-bit read addresses and five 17-bit training keys |
| A and B | 90 | Enabled registered 9-bit tag read data and 9-bit requested tags, five banks |
| Vote | 6 | Enabled registered predictions for base and five tagged banks |

In the upstream [TageTable](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/TageTable.sv#L48-L63), the read tag and the stored tag are captured before equality comparison. Here five comparisons select the longest matching direction as in [TagePredictor](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/TagePredictor.sv). The selected direction is ORed with a launched BTB direction for the regular branch feedback modeled by [BranchPredictor](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchPredictor.sv#L99-L145). The original controls gate whether an append occurs. Independent controls include combinations a running core may never produce.

These are observable timing boundaries. Tag data and prediction bits come from external inputs. R and W model endpoints for a table interface. Capture adds one checkpoint load per history bit. Missing costs include indexed array access, the actual backup file, BTB and address generation, loop overrides, alternate selection, table learning and the rest of the core. The layout cannot establish full-core period, program speedup or timing closure for an implementation of these memories.

## Where the paths change

All three Raw paths run from a requested tag in bank 4 through its comparison, selection and direction feedback to a requested tag in bank 64. Literal's longest paths are redirect offset to the 32-bit requested tag twice and training offset to the 32-bit training tag once. For Q, plan 314 goes from offset control Ctl_13 to the 16-bit requested tag's new high bit. Plans 315 and 316 start at bank 4's requested tag and end at the 64-bit bank's read address and requested tag, respectively.

Across the three plans Q increases the longest read path to bank 4 by 22.132–102.464 ps, bank 8 by 25.421–117.175 ps and bank 16 by 23.335–92.744 ps. The longest path from the restored word to a read key rises 82.190–122.234 ps for Q and 523.382–554.176 ps for Literal. Differences on unmodified logical paths reflect fanout, gate choices, clock and routing changes. On plan 314 the nominal global estimate puts Q 3.564 ps ahead of Raw. Extraction puts it 8.343 ps behind.

## Constraints, corner failures and verification

[Constraints](constraints.tcl) set one 1.80 ns clock, 10 ps initial clock transition, 80 ps setup and 20 ps hold uncertainty, input delays of 450/250 ps for max/min, BUF_X1 drive at 10 ps input transition, 4 fF output loads and output delays of 300/−50 ps. There are no timing exceptions. The synthesized clock tree is propagated. For each plan the same 375 signal pins, including the clock, and both supply pins are reused in every arm. The signal pins are ordered by SHA-256 of seed and pin name and distributed over four sides on metals 5 and 6. Cell placements optimize separately.

[Placement](place.tcl) uses the pinned Nangate45 power grid, 0.52 target density, timing and routability optimization, electrical repair before CTS, then setup and hold repair before global routing. This OpenROAD build gave EST-0104 on trial post-global-route resizing. The reported flow applies no resizing after global routing. Every global route has zero overflow. Every [detailed route](route.tcl) ends with an empty router DRC file. [Connection checks](connect.tcl) report each design routed and all power and ground shapes connected. These checks omit foundry signoff, antenna closure, filler insertion, power integrity and LVS.

The [timing reports](sta.tcl) include both the global estimate and detailed-route SPEF, each evaluated independently at typical 1.10 V / 25 °C, fast 1.25 V / 0 °C and slow 0.95 V / 125 °C. The three cell views use the same wire extraction per layout. They provide no RC corner variation. The minimum extracted hold margins across all layouts are +59.058 ps typical and +25.205 ps fast. Both views meet the assumed clock.

**Every slow view fails setup and hold.** Extracted slow setup equivalents are 3,592.667–3,628.431 ps Raw, 4,771.371–4,984.144 ps Literal and 3,477.215–3,777.319 ps Q. The worst slow hold slack is −62.336 ps. Failing hold paths start at input ports under the assumed input timing. No maximum capacitance, slew or fanout violations appear in the final checks. Each min and max endpoint report covers 483 D pins and 189 output pins. The 494–496 unannotated drivers in each layout are exactly unused QN outputs and clock dummy load outputs. No partially annotated drivers remain.

The [netlist proof](proof.py) cuts all flip-flops and gives their states, 185 data inputs and clock arbitrary binary values. It checks all 483 next-state and 483 clock equations plus all 189 outputs against an independently constructed behavioral model. It covers all five bank widths, feedback, repair, Literal's direct suffix scan and Q's two comparisons per bank across the ports. The global and detailed netlists agree after removal of unused supply ports. The proof does not test analog delay or full simulator wiring.

## Reproduction

The [archive](reports.json.xz) contains raw OpenROAD reports, pin placements, input, global and routed netlists, router DRC files and SAT logs. [The audit](audit.py) reconstructs the CSVs offline. The scratch check also verifies every DEF net is routed and every SPEF port and instance terminal matches the routed Verilog. The [geometry table](geometry.csv) records the digests of retained scratch DEF and SPEF files with the volatile SPEF date removed. Run here with assertions enabled.

```sh
python3 -B audit.py
```

The original machine was Darwin arm64, macOS 26.5.1. No OpenROAD was on PATH and the active Docker context lacked a running socket. The [LibreLane release](https://github.com/librelane/openroad-wheels/releases/tag/vv26.4.post5) and [experimental PyPI package](https://pypi.org/project/lln-openroad/26.4.post5/) identified the same wheel digest. The [preparation script](prepare.sh) extracts the digest-checked standalone CLI, OpenROAD e1af4a192d, only into scratch. It uses the [pinned public Nangate45 models](../../physical/technology.sha256) and the same [library verification](../../physical/verify_libs.py). No Docker, system installation, service or GUI was used.

For a fresh build, set SOOM to SoomRV at e680967754fc79d727e9919011e5cdcaee2cdb25. Provide Python 3.12 and [YoWASP Yosys 0.72](../../../synthesis/README.md) at fef57373c. YOSYS may point to the executable. OPENROAD optionally points to the already extracted CLI. The [run script](run.sh) uses one thread per layout. The original jobs also ran separate layout processes concurrently. Pinning and digest checks are strict, and another toolchain or architecture may produce different layouts.

```sh
src=$PWD
work=$(mktemp -d)
cd "$work"
bash "$src/prepare.sh" "$SOOM"
bash "$src/run.sh"
python3.12 -B "$src/audit.py" --scratch "$work"
```

# ASIC mapping of branch-history feedback

[The full E24 predictor comparison](FULL.md) includes the real lookup and update
logic, registered directions, history, a recovery path and faster candidate
logic developed after the isolated tests below. The results in this file
cover only the isolated E22 and initial E23 combinational paths.

The critical question is whether candidate computation fits before the next
prediction. Parallel candidates shorten the late control path, but the encoded
history path is still substantially longer than a conventional raw shift.
At 30 bits the early phase design needs about **434 ps** of advance availability
for history to tie the late path through the same selector. The original
serial raw control still has about **52 ps** less delay from late inputs.

These are technology-mapped combinational estimates for one isolated block.
A claim that the complete front end holds its clock would require integrated
timing analysis. Register timing, clock skew, routing, arrival times from the
BTB and prediction tables, speculation and recovery selection, address
generation, history storage and all remaining front-end logic are excluded.
There is no measured frequency, energy or whole-core area result here.

## Timing relief

The [lookahead design](ahead.sv) enumerates the only possible histories passed
forward through two fetch lanes. These retain the state or append 0, 1, 00
or 01. A taken enabled branch in lane zero suppresses lane one, matching
[RSD's fetch loop](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/FetchUnit/Gshare.sv#L145-L164).
Separate synthesis of the candidate network and the final one-hot selector
keeps the selector identical across encodings of a given width. The
[script](lookahead.py) checks cell types, connections and port identities for
that module. The candidate generator sees only history. The selector sees
the five words and both enable and direction pairs.

In E22, appending 00 either shifts normally, enters a uniform suffix, advances
a new run once, or increments an existing phase by two. Appending 01 shifts
the candidate for 0 by one and appends 1. In E23, the two-event result follows
from the decoded low history and two constant suffix bits. Check whether the
intermediate and final histories are fully periodic. For a continued run the
remaining age decreases by two with saturation. Entry at the first step uses
initial age minus one. Entry at the second uses the initial age. Both the
ordinary and precomputed designs implement the same transition.

The [mapped area and logic depths](ahead.csv) and [joined timing estimate](timing.csv)
below use serial / precomputed order in each cell. Each timing entry uses
the same independent Liberty calculation, a 10 ps transition into an external
BUF_X1 driver and a 4 fF load per output. The whole path is the slower of the
history and control paths given simultaneous inputs. The lead is how much
earlier history must arrive to leave only the control path exposed.

| Design | Mapped cells | Cell area (µm²) | Levels | Whole (ps) | Late controls (ps) | Required lead for precomputation (ps) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Raw 10 | 28 / 44 | 42.560 / 63.308 | 4 / 5 | 187 / 233 | 187 / 233 | 0 |
| E22 modulo 4 | 96 / 104 | 127.414 / 140.448 | 9 / 7 | 479 / 396 | 469 / 233 | 163 |
| E23 W10 k5 | 171 / 156 | 226.632 / 208.810 | 15 / 10 | 793 / 558 | 714 / 233 | 325 |
| E23 W10 k6 | 137 / 146 | 176.624 / 198.436 | 16 / 9 | 683 / 475 | 637 / 233 | 242 |
| Raw 30 | 74 / 116 | 128.212 / 156.408 | 5 / 6 | 206 / 259 | 206 / 259 | 0 |
| E23 W30 k22 | 353 / 403 | 447.146 / 478.534 | 20 / 13 | 970 / 692 | 844 / 259 | 434 |
| E23 W30 k22 no age | 236 / 330 | 335.160 / 397.670 | 18 / 13 | 983 / 591 | 778 / 259 | 332 |

All E23 rows here use period two and saturation, except the no-age control
which uses policy 3. For W30 k22 the estimated lead varies from 433.63 to
433.66 ps over the 5, 10 and 30 ps input-slew checks. This narrow sensitivity
covers only those assumptions. An implementation which cannot provide this
lead may still benefit from a partial overlap. For history arriving `L` ps
before controls, the modeled delay from the control arrival is
`max(history_ps - L, controls_ps)`. Apply the same formula to both controls
and proposals. In particular, the precomputed raw control itself is slower
than the original serial raw control.

### Two separate delay calculations

1. Yosys and ABC report delay after standard-cell mapping, buffering and
   sizing. [ABC reports for the lookahead blocks](proofs.txt) include the
   serial cone or the isolated candidate and selector modules. The W30 k22
   serial estimate is 940.39 ps, while the candidate and selector modules
   are 539.49 and 234.26 ps in isolation. Combining these maxima would count
   separate boundary conditions and potentially unrelated arcs.
2. [timing.py](timing.py) reads the flattened mapped topology, sums nominal
   pin capacitances and output loads, and interpolates the Liberty 7×7 delay
   and slew tables. It propagates worst rising and falling arrivals and slews
   separately for history and controls. It includes the external driving
   buffer delay, uses every conditional timing arc without sensitization
   analysis and independently takes the largest slew and arrival for each
   polarity. This can be pessimistic. The code verifies interpolation at
   table knots, reports any extrapolated or overloaded nets, and checks the
   identical control path across precomputed variants. None of the 42 cases
   required extrapolation or exceeded a cell load limit. The timing estimate
   uses zero wire capacitance and has no signoff calibration. OpenSTA was
   unavailable in this environment.

## E22 isolated shapes and mode controls

[All 36 mappings](mapping.csv) use constant modes 0 through 7, the
[original E22 transition](../e22/advance.svh), and four [wrapper shapes](top.sv).
At a 4 fF load the ABC results are as follows, with raw / modulo-4 in each cell.

| Shape | Mapped cells | Levels | Area (µm²) | ABC delay (ps) |
| --- | ---: | ---: | ---: | ---: |
| Unconditional | 0 / 28 | 0 / 3 | 0 / 38.304 | wiring / 238.86 |
| One enabled update | 11 / 41 | 2 / 4 | 20.482 / 57.456 | 97.97 / 276.59 |
| Two independently enabled updates | 22 / 97 | 3 / 9 | 45.486 / 120.498 | 153.47 / 478.57 |
| Two lanes with taken-first suppression | 28 / 96 | 4 / 9 | 42.560 / 117.306 | 161.64 / 463.49 |

ABC has no cell timing arc for a directly wired raw shift. Routing delay
remains unknown. For the last row, 1 fF gives 153.90 / 447.97 ps and 16 fF
gives 169.60 / 484.62 ps. Each load was remapped. The two wrappers in
[top.sv](top.sv) and [ahead.sv](ahead.sv) express equivalent serial logic
in different forms. ABC maps the 4 fF serial modulo variant to 463.49 ps
in the first and 449.45 ps in the second. Use comparisons within a wrapper.
This implementation sensitivity and the unmodeled wiring warrant caution
when interpreting small differences.

## Verification

* [Icarus testbench](tb.sv) against [E21](../e21/history.hpp) through a
  [C++ oracle](oracle.cpp). Every source and mapped E22 design passed all
  16,384 binary assignments of history, directions and enables, including
  unused ports in the smaller shapes. Mode 6 uses policy 1 with k=5.
  [Evidence](evidence.txt) includes cell counts, raw ABC summaries,
  input digests and mapped netlist digests. [Paths](paths.csv) includes
  endpoint names, cell counts along the estimated timing path and the
  independent sum of cell footprints. Maximum structural levels count
  mapped gates and buffers and may differ from the timing path.
* [phase.svh](phase.svh) implements [E23 Phase](../e23/phase.hpp) using
  shifts, ORs and constant-width masks. At fixed period, motif replication
  is wiring. [The Verilator test](check_phase.cpp) passed 262,144 W=10
  differential checks across all valid k, p, policies 0–3, both outcomes
  and high-bit contamination. It passed 3,824,000 W=30 checks across
  k=20, 22, 24, 26 and p=1, 2, 3, 4, 6, 8 covering arbitrary samples,
  continued periodic runs and all rich phases per motif. This larger-width
  C++ comparison is sampled outside the rich states.
* [The SAT miter](miter.sv) checks that the serial RTL, corresponding
  proposed implementation and flattened mapped gates agree for all input
  assignments. All 14 proofs passed. The SAT specification uses the same
  one-step function as the serial design. It verifies composition and
  mapping, with the separate C++ test checking that function.

## Technology and reproduction

[YoWASP Yosys 0.72](https://pypi.org/project/yowasp-yosys/0.72.0.0.post1310/)
uses [ABC technology mapping](https://yosyshq.readthedocs.io/projects/yosys/en/latest/cmd/index_passes_techmap.html)
with BUF_X1 drive. The [pinned Nangate45 typical Liberty](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/blob/bf9f1d2b54e0a34cd87dc9c09b47aa2719a8d15b/flow/platforms/nangate45/lib/NangateOpenCellLibrary_typical.lib)
specifies 25 °C and 1.10 V. The [matching macro LEF](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/blob/bf9f1d2b54e0a34cd87dc9c09b47aa2719a8d15b/flow/platforms/nangate45/lef/NangateOpenCellLibrary.macro.lef)
supplies an independent cell-area check. Both downloads are digest-checked
and remain in scratch. Each NAND2_X1 equivalent represents 0.798 µm².
The reported area excludes the external input driver, layout whitespace
and the processor's existing state.

From this directory, use Python 3.12 with uv, curl, a C++17 compiler,
Icarus Verilog 13.0 and Verilator 5.052. The script installs pinned tools
in temporary storage, maps the blocks, checks equivalence and compares
the generated summaries to the archived files.

```sh
PYTHON=python3.12 bash rebuild.sh
```

The original run used Python 3.12.13, Apple Clang 21.0.0 and Yosys commit
`fef57373c`. Full netlists and logs remain under the printed scratch path.

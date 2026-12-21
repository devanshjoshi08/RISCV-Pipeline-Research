# Physical timing of 30-bit history feedback

**The measured history path is longer in both phase designs.** In the
nominal global-routing estimate, the path through the history sent to the
table grows by 329 ps for period two and 307 ps for period twelve. The
longest register-to-register path in all three designs instead follows a
previous direction through next-PC selection and a new lookup. That path
grows by 18 and 26 ps, comparable to a one-percent cycle benefit. No
full-core frequency, timing closure or execution-time speedup follows from
these numbers.

[Area and wire data](physical.csv) · [Per-component areas](areas.csv) ·
[OpenSTA path groups](paths.csv) · [Clock sensitivity](sensitivity.csv) ·
[Electrical checks](checks.csv) · [Coverage](coverage.csv) ·
[Endpoint counts](endpoints.csv) · [Wire sensitivity](rc_sweep.csv) ·
[Reproduction](REPRODUCE.md) · [Raw reports](reports/)

## Matched global routes

One common 390 × 390 µm die, core rows snapped to about 144,100 µm²,
identical locations for all 305 signal pins, one placement per design.
The figures below are summed cell areas. The die stays constant.
The measured global wirelength is the sum of routing estimates across
signal and clock nets. All three global routes have zero congestion
overflow. The estimates include a power grid and a propagated clock tree.

| Design | Mapped µm² | After CTS and routing repair µm² | Cells | Global wire mm |
|---|---:|---:|---:|---:|
| Raw serial | 58,937.886 | 70,558.36 | 37,305 | 1,363.735 |
| Phase split, p=2 | 59,436.104 | 71,272.04 | 37,683 | 1,377.969 |
| Phase split, p=12 | 59,378.382 | 71,192.24 | 37,631 | 1,383.597 |

The area changes are +0.845% and +0.747% before placement, +1.011% and
+0.898% after clock-tree synthesis, buffering, resizing and global routing.
The controller alone grows from 746.130 to 1,415.386 or 1,413.790 µm²
after resizing. Each phase design also requires six tie cells occupying
3.192 µm². A 4,096-bit flop-based table with three logical reads dominates
the area. SRAM implementation, ports and timing would need separate study.

## How to read the timing

[Constraints](constraints.tcl) set a 3.20 ns clock, 10 ps initial clock
transition, setup/hold uncertainty of 80/20 ps, data inputs arriving
450/250 ps after the reference clock for max/min analysis, BUF_X1 input
drive with 10 ps input transition, 4 fF output loads and output delays of
300/−50 ps. All inputs and outputs are constrained. No multicycle or false
paths are granted. OpenSTA propagates the synthesized clock. Each setup
entry below is the period minus the reported slack in picoseconds, so it
includes clock effects, setup and uncertainty. The last row is a margin.

| Typical 1.10 V, 25 °C | Raw | p=2 | p=12 |
|---|---:|---:|---:|
| Slowest setup, all paths | 2,968 | 2,919 | 2,903 |
| Slowest register-to-register, via next PC | 2,516 | 2,533 | 2,542 |
| History or direction register via fetch history | 1,954 | 2,283 | 2,261 |
| History register to direction register | 1,850 | 2,283 | 2,261 |
| Result checkpoint to controller | 1,792 | 2,195 | 2,138 |
| History to captured checkpoint | 384 | 401 | 389 |
| Dispatch packet to queue | 394 | 395 | 394 |
| Queue to registered result | 512 | 440 | 438 |
| Worst hold slack | +79 | +78 | +80 |

The externally supplied training PC starts the slowest overall setup path
in every corner. The controller has no influence on this logical path, but
its placement and timing change across layouts. The apparent reductions
in whole-block period cannot be attributed to faster training. In particular,
the raw training path traverses a gate driving 70.70 fF against a 63.32 fF
limit. At nominal voltage the layouts have 15, 11 and 11 maximum-capacitance
violations and 0, 2 and 1 excessive transition times. None of the reported
nominal internal, history or restore paths contains a flagged pin.
At the slow corner both phase internal worst paths traverse one flagged
gate each. All timing figures are estimates, with possible extrapolation.

| Liberty view, common global wire model | Raw ps | p=2 ps | p=12 ps |
|---|---:|---:|---:|
| Fast, 1.25 V, 0 °C, all paths | 1,905 | 1,889 | 1,876 |
| Fast, registers only | 1,451 | 1,464 | 1,466 |
| Slow, 0.95 V, 125 °C, all paths | 9,289 | 9,102 | 9,100 |
| Slow, registers only | 8,759 | 8,825 | 8,964 |

All slow-corner designs fail setup at the imposed clock. The minimum hold
margin across the nine cases is +44 ps. The three cell corners share the
global-routing parasitic model. They do not constitute extracted RC corners
or silicon signoff. [Corner reports](reports/) print duplicate library-name
warnings because all files declare NangateOpenCellLibrary. Each path records
its explicit corner. The typical view reproduces the single-library max/min
results from the final routing pass.

[Clock sensitivity](sensitivity.csv) also evaluates max input offsets of
250 and 650 ps with slew fixed. It shifts primary-input arrival times by
the offset change, holding the physical layout and all other constraints
fixed. The internal-only rows isolate register-to-register setup paths.
They exclude upstream arrival entirely. If only that loop limited the
core, the nominal period increases of 0.705% and 1.036% would require cycle
reductions of 0.700% and 1.026% to break even. The slow-corner thresholds
would be 0.741% and 2.284%. The break-even reduction is
`1 − raw_period / phase_period`. Negative values mean a hypothetical cycle
increase could be tolerated. No frequency change is assumed for the RSD
cycle counts.

## Boundary, storage and routing

[Top-level wiring](top.v) preserves the
[repaired shared two-lookup table and controller](../../synthesis/FULL.md).
The period-twelve arm substitutes [the direct split](../run/split12.sv)
and selects period twelve for both repair functions. The
[period-twelve check](../run/check12.sv) covers the transition separately.
All have W=30, k=22 where applicable, two prediction lanes, a single
training service and two repair lanes with lane one having final priority.

[The additional logic](glue.sv) implements the two-lane BTB target choice
with older-lane priority, two higher-priority recovery PCs, the
[jump control](../../experiments/jumps.py) and the
[E27 suppression of a discarded second conditional](../../e27/patch.py).
External update enables represent active nonstalled fetch lanes. The
[original next-PC selection](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/Pipeline/FetchStage/NextPCStage.sv#L139-L168)
depends on the previous direction. Treating the fetch PC as an independent
input hides that loop.

The checkpoint model follows the integer issue payload. RSD copies branch
prediction metadata [at dispatch](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/Pipeline/DispatchStage.sv#L128-L145)
through the [integer issue queue](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/Scheduler/IssueQueue.sv#L131-L142)
and [into the branch result](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/Pipeline/IntegerBackEnd/IntegerExecutionStage.sv#L206-L238).
Charging 64 active-list entries for these checkpoint bits would be
inappropriate. The modeled slice has one shared 30-bit stall snapshot,
two 30-bit packet registers, a 16 × 30 two-write/two-read queue, and two
30-bit result registers. This adds 630 flops to the prior 4,128. Each arm
uses the same 630 checkpoint bits. The slice costs 6,845.776 µm² mapped,
then 7,540.036 / 7,574.882 / 7,561.848 µm² after resizing. Inserted clock
and signal buffers are counted separately. [Area accounting](areas.py)
walks the fanin of all 630 registers inside the added module and sums each
cell once using the same LEF. The rest of that module implements PC and
lane selection.

[Direct bus capacitance](bus_capacitance.csv) and
[per-bit values](net_capacitance.csv) come from the global estimator's
SPEF output with pin capacitances excluded. The 60 named restore nets
total 167, 189 and 232 fF. The 30 named history-to-table nets total 171,
223 and 219 fF. Buffers split some electrical nets. These sums omit
segments with new internal names. They are local net measurements,
unsuitable for energy estimation.

This is a checkpoint data-path surrogate. Queue eligibility, addresses,
stall timing, branch validity and resolved outcomes are external. Actual
stage distances through decode, rename, execution and replay are collapsed.
The BTB array, PC increment and cache-line controls, training arbitration,
memory predictor and the rest of the processor remain outside the layout.
Only one floorplan was run. Small differences can reflect placement and
buffer choices.

## Independent audit of the earlier estimate

[The legacy wrapper](describe.py) drives every nonclock input with an
explicit BUF_X1. [The audit](audit.tcl) uses 10 ps transitions, 4 fF
output loads, ideal clocks and no I/O offsets, uncertainty or wire delay.
It leaves next-PC logic and checkpoint transport external. The earlier
[table](../../synthesis/whole.csv) reports 2,144 and 2,149 ps for the
whole block and 1,708 and 1,997 ps through history. OpenSTA reports
2,129 and 2,133 ps for the whole block and 1,703 and 1,989 ps through
history. The p=12 values are 2,133 and 2,017 ps. The worst path starts
at fetch_pc[3] each time. Both calculations agree that the history
feedback path slows. The few picoseconds of difference in whole-block
timing are smaller than the discrepancy between timing methods.

For p=12 the earlier phase implementation's conservative range
restriction 2p ≤ k would exclude the design. The direct single-template
transition only needs k ≥ p. The [separate miter](../run/check12.sv)
and [proof log](../run/miter12.log) cover this specialization and the
split two-lane implementation.

## Route repairs and independent checks

The first hierarchical import left the top terminal update_en[0] on
effective[0] with zero loads. The three receivers were on a different
net. The parasitic annotation report exposed this disconnect.
[The repair](alias.tcl) reconnects the terminal on the saved clock-tree
database and checks the three receivers before routing again. All
reported route timings use this repaired network. Placement and clock
tree construction predate the repair. Treat times in place.log and the
superseded global.tcl pass as invalid.

The first detailed-route trials rejected ordinary nets with a power or
ground type. [The final repair flow](fix.tcl) realizes constants with
individual tie cells, deletes only the now-empty constant nets, buffers
inputs, requests a 220 µm wire limit and 20% transition and capacitance
margins, then applies a second 12% repair on global routes. OpenROAD warns
that the short wire limit can increase delay. The electrical violations
above remain. A preliminary report request filtering directly on nets
crashed the tool. The retained timing scripts select the attached pins
and check the printed history, next-PC and restore nets. Clock arrival
times are printed on full paths. A separate all-pairs clock skew report
was abandoned due to runtime.

[The coverage check](coverage.csv) accounts for 272 data inputs, 32
outputs, one clock and 4,758 registers. OpenSTA reports no unconstrained
endpoints and zero partially annotated drivers. [An independent netlist
check](annotation.py) accounts for every unannotated driver. These are
4,757 unloaded flip-flop outputs, 139 / 139 / 136 unused dummy-clock
outputs, and the two ignored low bits of both update_pc and fetch_pc.
The counts of loaded nets, 37,436 / 37,814 / 37,765, agree with the SPEF
net counts. The [timing parser](summarize.py) checks propagated clocks,
reported corners and expected nets on selected paths. It also intersects
violating pins with the printed critical paths.

[Structural checks](links.py) on Yosys exports compare the mapped and
post-global-route designs. They follow chains of noninverting buffers,
normalize constant drivers and drive strengths, and compare the
nonbuffer cell types and signal drivers at every nonbuffer input and
primary output. All 90,112 / 91,218 / 91,085 pin comparisons passed,
including the clock connections. As a separate behavioral check,
[a C++ oracle](vectors.cpp) and [Icarus testbench](check.sv) compare
history and both directions after each transition. Each design passed
both before placement and after global routing. After 512 reset clocks
each test checks 2,048 transitions and 4,096 predictions, including 25
cases suppressing a second conditional after an older unconditional
jump and 1,009 repair requests, 637 of which are conditional. This is
zero-delay simulation on directed and randomized inputs. Queue addresses
are externally supplied and need not describe a valid processor trace.

The primary vectors include a repeating period-three training segment.
Their raw and p=2 files are identical, so they alone cannot demonstrate
the period-two encoding change. A [supplementary check](directed.sh)
drives the three exported netlists with identical input fields, including
explicit alternating, period-three and constant stretches on the same PC. It compares
512 additional transitions and 1,024 predictions per design. The oracle
counts updates whose result differs from a raw shift of the same state
and bit. The counts are 17 fetch updates and 141 repairs for p=2
and 18 fetch updates and 197 repairs for p=12. Compared with raw,
[the checked traces](vectors.py) differ in history on 145 and 201
cycles respectively. Both phase arms produce different direction pairs
on nine cycles. These are coverage counts for synthetic stimuli.

## Sensitivity to wire assumptions

The [wire experiment](rc.tcl) holds the typical cells, topology and
global routing fixed. It scales both resistance and capacitance on all
ten metal layers together by 0.8, 1.0 or 1.2, then re-estimates
parasitics and propagates the clocks. Via parameters stay unchanged.
These perturbations test the sensitivity to the wire model. They are
not process-corner extractions. The [nominal rerun](rc_sweep.csv)
matches startpoint, endpoint and slack for all five selected checks.

| Change relative to raw at the same wire scale | ×0.8 | ×1.0 | ×1.2 |
|---|---:|---:|---:|
| Register to register, p=2 | +0.94% | +0.70% | +0.48% |
| Register to register, p=12 | +0.99% | +1.04% | +1.28% |
| Via fetch history, p=2 | +17.69% | +16.85% | +15.80% |
| Via fetch history, p=12 | +16.75% | +15.72% | +14.48% |

One pin on the p=12 register-to-register path violates an electrical
limit at ×1.2. All layouts retain positive whole-block setup and hold
margin at 3.20 ns in the three typical-cell experiments. The result is
specific to this route and the input timing assumptions above.

## Endpoint failures at the imposed clock

An [independent enumeration](endpoints.tcl) records the worst path
for each unique capture pin and output, separately for setup and hold
at every corner. All 18 lists contain 4,790 distinct endpoints. They
cover the same 4,096 table D pins, 32 controller D pins, 630 checkpoint
D pins and 32 output ports within each layout. The worst slacks and
endpoints match the original full-path reports. The worst output setup
requirement never exceeds the worst register-to-register requirement,
which also validates the omission of register-to-output paths in the
input-arrival sensitivity calculation.

At 3.20 ns [all three slow views](endpoints.csv) have 4,082 failing
setup endpoints, comprising 4,080 table captures and both direction
captures. The summed negative setup slack across those endpoints is
−19.41 / −19.61 / −19.59 µs respectively. At typical and fast views
there are zero setup failures. All nine cases have zero hold failures.
Electrical violations and incomplete detailed routing remain separate
limitations.

## Detailed routing stopped early

The [bounded detailed routes](cap_route.py) for raw and p=12 both
finished pin access and track assignment. During the first optimization
iteration the Docker clients both reported unexpected EOF after about
18½ minutes. The daemon socket was unavailable on the immediate recheck.
The 20-minute timeout had not fired. At the last progress sample,
40% of iteration zero, TritonRoute reported **2,758 provisional
violations for raw** and **2,908 for p=12**. These are intermediate
counts, unsuitable for comparing final routability. The raw logs and
ten-minute snapshots are in [raw_serial](reports/raw_serial/) and
[phase12](reports/phase12/). There was no completed detailed-route
database, final DRC report or extracted timing. No detailed route of
the corrected p=2 layout was attempted. All physical delay estimates
here stop at global routing.

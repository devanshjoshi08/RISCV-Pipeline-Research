# E24 mapped predictor and history feedback

The split implementation shortens the 30-bit phase feedback path from
2,395 to 1,997 ps in this model. Raw feedback is faster at 1,708 ps.
The longest modeled raw path starts at the fetch PC. It remains the longest
path for the split implementation. The estimated worst active path differs
by 5 ps, below the precision this unplaced model can establish.
Timing closure on an integrated core is unresolved.

| History control | Cells including flops | Cell area (µm²) | Feedback (ps) | Longest active path (ps) | Starts at |
| --- | ---: | ---: | ---: | ---: | --- |
| Raw serial | 32,158 | 51,835.154 | 1,708 | 2,144 | Fetch PC |
| Raw precomputed | 32,200 | 51,863.350 | 1,764 | 2,144 | Fetch PC |
| Phase serial | 32,589 | 52,372.208 | 2,395 | 2,395 | History register |
| Phase precomputed | 32,639 | 52,403.596 | 2,100 | 2,149 | Fetch PC |
| Phase split | 32,555 | 52,333.372 | 1,997 | 2,149 | Fetch PC |

[The whole-block results](whole.csv) report a 498.218 µm² increase in cell
area, about 0.96%, from raw serial to phase split. The 288.92 ps feedback
increase is 16.92%. [The endpoint breakdown](whole_paths.csv) separates the
register feedback loop from paths starting at the PC, BTB outputs,
recovery inputs, or update service. Feedback takes the longest path from
the history or direction register to either of those two registers.
The active maximum includes the training path, which is 2,062 ps throughout.
The training service PC starts that path. Reset timing is reported separately.
Across the compared controls the fetch-PC path ranges from 2,144 to 2,149 ps.
Each ends at lane one's direction register. A different fetch-PC arrival,
increment implementation, memory design or placement could expose the
additional feedback latency.

## Boundary and procedure

[The unmodified E24 RTL](../e24/Table.sv) includes two adjacent lookups,
the concurrent training service and all four tagged banks, base counters,
preference table and allocation state. [The table script](table.ys) uses
the Yosys slang frontend for its dynamically indexed packed structs.
It produces a single mapped table shared by all five designs, with 4,096
DFF_X1 and 27,642 combinational cells. The isolated ABC estimate for that
module was 1,918 ps from a fetch-PC input to a direction output. This excludes
the surrounding controller and register timing.

The [controller](shell.sv) follows [E24's connection](../e24/patch.py).
It uses 30 history and two direction flops. The previous registered directions
and the two BTB-hit, conditional and enable flags generate a predicted history.
Either recovery lane can override it using its saved 30-bit checkpoint. A
conditional repair advances the saved history with the resolved outcome.
Lane one has final priority. The same resulting word drives the history
register and the table's fetch input. Both direction outputs are captured
at the next rising edge. Each controller exposes its registered history and
directions with 4 fF loads. This captures the current checkpoint and both
restore buses. Storage and distribution of outstanding checkpoints in the
active list, BTB arrays, service queue arbitration and upstream valid signals
remain outside the boundary. A direction lookup also requires valid fetch PC
and bank contents. No speculative assumption grants history an early arrival.

[The integration script](whole.py) joins the mapped modules at their matching
bits and recomputes pin capacitance across the boundary. The shared table
uses flop arrays and multiplexers for all read ports. This is a large,
deliberate storage choice which reduces the relative area fraction of the
controller. Custom SRAMs could alter area, latency and port feasibility.
There is no added speculative buffer in the proposed implementation.

The [timing method](timing.py) uses nominal Liberty pin load, no interconnect
delay, and 10 ps transitions entering clock pins and external BUF_X1 drivers.
It includes the DFF_X1 rising-edge clock-to-Q or clock-to-QN arc on internal
launches and slew-dependent setup at capture. Nonclock inputs include the
driving buffer delay. They have no fixed external arrival offset. Logic depth
counts gates and buffers excluding launch and capture flops. The longest
structural path can differ from the largest delay. The calculation checks
interpolation ranges and max loads and propagates slew and arrival envelopes
independently. There is no path sensitization, extracted wiring, skew,
clock tree, hold check or process-corner sweep. This is an engineering
estimate under the stated assumptions.

Three common table buffers exceeded their library output load. Their
[measured loads](resize.csv) were 62.00–64.12 fF against a 60.65 fF limit.
[The repair script](repair.py) upsizes exactly those BUF_X1 cells to BUF_X2,
checks unchanged wiring and gate identities elsewhere, and reruns mapped
simulation. All five final estimates have zero load or interpolation flags.
[The initial results](whole_unrepaired.csv) and [their paths](whole_paths_unrepaired.csv)
are retained. The total area increased by 0.798 µm² for each design.

## Faster direct candidates

For W=30, k=22, period two, even and odd suffix positions must each agree.
The low 22 bits shift normally. A matching suffix plus the expected top bit
identifies the extended state. One or two appended outcomes may continue,
exit, or enter a full motif. An exit uses the reconstructed high bits.
Two successive full hits subtract two with saturation, and a first-step
entry followed by a continuation subtracts one from the initial age.
Each of the four nontrivial candidate words depends only on the original
history. The same five-way late selector remains in all controls.

[Six implementations](fast30.csv) were compared after inspecting the
initial design. This is an engineering exploration. The table below uses
only the isolated combinational block and its matched selector, excluding
the predictor and state flops. These delays are separate from the whole-block
timing above.

| Style | Calculation | Cell area (µm²) | Whole cone (ps) |
| ---: | --- | ---: | ---: |
| 1 | Shared decoded age and direct subtraction | 453.796 | 698 |
| 2 | Parallel borrow terms | 447.944 | 665 |
| 3 | Precompute the four pair orientations | 483.588 | 677 |
| 4 | Even/odd reductions with subtraction | 400.330 | 589 |
| 5 | Even/odd reductions with parallel borrow | 422.940 | 581 |
| 6 | Even/odd reductions, parallel borrow and one-hot phase choice | 408.310 | 551 |

[Styles 1–3](early30.sv) and [styles 4–6](split30.sv) share a 259 ps control
path. Style 2 exceeded one load limit and used extrapolation on that net.
Style 6 has no range violation. Its isolated history path still needs
292.49 ps of real lead time for the selector to dominate. Each control
has a [SAT equivalence check](direct_miter.sv) against the serial reference
for arbitrary history, directions and enables. [All six proofs](fast30.txt)
passed. Style 6 was selected for the shared-table comparison.

## Validation and rebuild

The [gate-level table check](gate_check.sv) compares 4,096 predictions over
2,048 cycles with [the compact C++ model](../compact/tage.hpp), after 512
reset clocks. The [whole-block check](system_check.sv) exercises the five
controller netlists with the same mapped table, with both normal fetches and
two independent repair lanes. [The oracle](system_oracle.cpp) computes expected
history and directions at each edge. The test checks the combinational result
before the edge and both registers after the edge. These are deterministic
simulation checks. [Gate-level evidence](full_evidence.txt) records the input
and netlist digests, both table runs and the 1,024 successful transitions
for each of five whole-block variants. The SAT proofs above cover just the combinational candidate
function. [Rebuild instructions](README.md#technology-and-reproduction) cover
the complete experiment.

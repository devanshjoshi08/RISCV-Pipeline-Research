# CVA6 SGF resolution-trained performance experiment

## Result

The bounded B/C experiment is architecturally clean, but it does **not** show
an overall SGF performance benefit on CVA6 with this fixed small predictor.
All four pilot workloads passed exact architectural equivalence and showed a
measurable timing or miss difference, so the unchanged experiment proceeded to
the full ten-workload suite.  Across all ten workloads, the geomean SGF
speedup is **0.99873x**, a **0.127% slowdown**.  The result therefore does not
replicate the custom core's roughly 1.5–1.8% geomean gain under this CVA6
resolution-update model.

The pilot alone has a **1.00240x geomean speedup**.  That number is not a sound
overall conclusion: branch-heavy and CoreMark improve, crc32 is effectively
unchanged, and huffbench regresses.  The six-workload extension exposes further
regressions.

## Architectural correctness

Every B/C pair used the same RV64 byte image and produced:

- identical retired-instruction counts;
- identical eligible conditional-branch counts;
- the expected 64-bit terminal signature; and
- a byte-identical ordered RVFI trace.

The trace comparison covers retirement order, PC, instruction bits,
trap/interrupt/cause, privilege mode, integer destination and value, and memory
address, masks, read data, and write data.  All ten pairs passed.  The full-core
harness rejects SYSTEM/CSR instructions inside the measured region, preventing
timing CSR values from being normalized away.  It also asserts that every raw
eligible conditional resolution has valid SGF checkpoint metadata, that the
raw eligible-resolution count equals the actual predictor-update count, and
that misses never exceed branches.  Verilator assertion/error scans were clean.

Wrong-path or killed instructions are absent from the architectural RVFI
stream.  The state-bearing trace and terminal output match exactly between B
and C, including the directed stall, redirect, flush, and exception ownership
checks completed in the preceding feasibility phase.  Thus the experiment
satisfies the architectural rule: wrong-path and killed work does not alter
architectural state.

The branch-heavy pair was rerun from reset after the suite.  Both metrics and
the full trace hashes reproduced exactly; its B and C traces also had the same
SHA-256, `911ff6c45f6bbd8302f1e623129d898c8a03793c62025e4c7fc7f871deab1cf6`.

## Predictor-state approximation

This is explicitly a **resolution-trained predictor experiment**.  Predictor
state is microarchitectural.  A younger branch may resolve and update the PHT
and resolved GHR one cycle before an older exception kills it.  No
retirement-time training or rollback hardware was added.  The earlier
`late_fault` directed test demonstrates this boundary.

B and C nevertheless use the identical update and kill policy:

- update event: resolved conditional branch with a valid carried checkpoint
  and no same-cycle execute flush;
- same host predictor clear, squash, and recovery events;
- same 64-entry PHT, six-bit GHR, two-bit counter, `01` initialization, and
  `PC[6:1] XOR GHR` index;
- same checkpoint-indexed PHT training rule; and
- unchanged CVA6 BTB and RAS implementation and policy.

The only intended B/C difference is the prediction history presented to the
same table.  B uses resolved/non-speculative GHR.  C advances speculative GHR
on accepted conditional predictions and restores it from resolved history on
the matched recovery events.  CVA6's native BHT remains instantiated but its
direction output is unused in both configurations.  BTB/RAS runtime state can
diverge as a downstream consequence of fetching different predicted paths;
their hardware and policy are still identical.

This approximation means the results evaluate **SGF history freshness under
CVA6's resolution-time update model**.  They do not establish behavior for a
retirement-precise predictor.

## Pilot B/C comparison

Cycles cover the interval after retirement of the start-marker store through
the completion-marker cycle.  Instruction counts exclude both marker stores.
Conditional branches and misses use the exact event that trains the matched
gshare predictor.  `MPKI = 1000 × misses / retired instructions`, and speedup
is `B cycles / C cycles`.

| Workload | B cycles | C cycles | B/C instructions | B/C cond. branches | B misses | C misses | B MPKI | C MPKI | B CPI | C CPI | SGF speedup |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CoreMark | 6,046,540 | 6,002,830 | 4,048,351 | 684,155 | 121,337 | 114,363 | 29.971956 | 28.249280 | 1.493581 | 1.482784 | **1.007282x** |
| branch-heavy | 15,198 | 14,914 | 9,864 | 2,013 | 569 | 524 | 57.684509 | 53.122466 | 1.540754 | 1.511963 | **1.019043x** |
| huffbench | 3,968,191 | 4,034,340 | 2,608,452 | 620,566 | 90,458 | 102,929 | 34.678806 | 39.459802 | 1.521282 | 1.546641 | **0.983604x** |
| crc32 | 4,882,093 | 4,882,088 | 4,357,492 | 174,591 | 183 | 182 | 0.041997 | 0.041767 | 1.120391 | 1.120389 | **1.000001x** |
| **Geomean** |  |  |  |  |  |  |  |  |  |  | **1.002400x** |

All four signatures match: CoreMark `e7141fd78e3afcaf`, branch-heavy
`0000000000000361`, huffbench `0000000100000000`, and crc32
`0000000100002ca9`.  The measurable-effect gate passed because branch-heavy,
CoreMark, and huffbench have material miss and cycle differences.  No predictor
parameter was changed in response.

## Full-suite follow-on

| Workload | B misses | C misses | B cycles | C cycles | SGF speedup | Outcome |
|---|---:|---:|---:|---:|---:|---|
| branch-heavy | 569 | 524 | 15,198 | 14,914 | 1.019043x | improves 1.904% |
| CoreMark | 121,337 | 114,363 | 6,046,540 | 6,002,830 | 1.007282x | improves 0.728% |
| huffbench | 90,458 | 102,929 | 3,968,191 | 4,034,340 | 0.983604x | regresses 1.640% |
| crc32 | 183 | 182 | 4,882,093 | 4,882,088 | 1.000001x | effectively neutral |
| aha-mont64 | 118,944 | 122,250 | 2,840,645 | 2,859,058 | 0.993560x | regresses 0.644% |
| edn | 9,412 | 9,410 | 4,928,358 | 4,928,348 | 1.000002x | effectively neutral |
| matmult-int | 16,635 | 16,632 | 6,064,240 | 6,064,222 | 1.000003x | effectively neutral |
| nettle-aes | 7,232 | 9,509 | 6,304,510 | 6,316,969 | 0.998028x | regresses 0.197% |
| sglib-combined | 144,610 | 145,292 | 5,148,501 | 5,146,377 | 1.000413x | improves 0.041% |
| statemate | 36,651 | 46,633 | 5,552,045 | 5,631,912 | 0.985819x | regresses 1.418% |
| **Geomean** |  |  |  |  | **0.998730x** | **0.127% slowdown** |

Using ±0.01% as a practical-neutral band, SGF improves three workloads, is
neutral on three, and regresses four.  Total conditional misses rise from
546,031 to 567,724, and total cycles rise from 45,750,321 to 45,881,058.  The
geomean is the primary unweighted suite aggregate; the totals are included only
as a secondary size-weighted view.

`sglib-combined` is a useful caution: C records 682 more conditional misses but
2,124 fewer cycles.  Cycle behavior is an end-to-end result of prediction,
redirect timing, cache state, and host frontend behavior, so miss count alone
does not determine elapsed cycles.

## Reproducibility and scope

The isolated checkout is
`/Users/satya_anandh/Developer/cva6-sgf-feasibility`, branch
`research/sgf-feasibility`, pinned at
`81245a47fad8fe1a5d562d953ef2662e099def76`.  B was compiled with
`SGF_SPECULATIVE=0`; C used `SGF_SPECULATIVE=1`.  The runner hashes RTL,
harness source, and compile flags before reusing a binary.

CoreMark is pinned to revision
`1f483d5b8316753a742cbf5590caf5bd0a4e4777`; Embench-IoT is pinned to
`09c2ed8c3b7008c95d08b038de4a3f6dc103ed70`.  Images use GCC 16.2.0,
`-O1 -march=rv64imac_zicsr -mabi=lp64`, a deterministic logical CoreMark
timer, and identical image hashes for B and C.  This is a simulation workload,
not a publishable standards-compliant CoreMark score.

Detailed pilot rows are in [cva6_pilot_results.csv](cva6_pilot_results.csv).
The automatically triggered ten-workload results are in
[cva6_full_results.csv](cva6_full_results.csv), and the captured console/result
logs are under [cva6_feasibility/logs/performance/](cva6_feasibility/logs/performance/).
The experiment contract, source, and complete RVFI traces remain in the
isolated checkout under `verif/sgf_feasibility/`; no custom-core RTL was
modified.

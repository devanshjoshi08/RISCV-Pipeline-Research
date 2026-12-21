# CVA6 feasibility modification inventory

Working checkout: `/Users/satya_anandh/Developer/cva6-sgf-feasibility`  
Branch: `research/sgf-feasibility`  
Pinned base: `81245a47fad8fe1a5d562d953ef2662e099def76`

All implementation changes are guarded by `SGF_FEASIBILITY`. B uses
`SGF_SPECULATIVE=0`; C uses `SGF_SPECULATIVE=1`. Generated Verilog and build
products were not edited.

## Core RTL and source manifests

| File in isolated checkout | Change |
|---|---|
| `core/frontend/gshare_sgf.sv` (new) | Shared 64-entry, two-bit gshare PHT; six-bit resolved/speculative histories; matched B/C switch; checkpoint-indexed training; recovery-priority assertions. |
| `core/cva6.sv` | Adds checkpoint/valid fields to packed prediction and resolution records, simulation-only identity tags, and execute-flush qualification to the frontend instance. |
| `core/frontend/frontend.sv` | Instantiates/selects matched gshare direction prediction; defines accept, resolve, squash, and clear events; adds dynamic checkpoint ownership assertions and debug state. |
| `core/frontend/instr_queue.sv` | Stores, rotates, and emits checkpoint metadata and simulation tags with the corresponding instruction, including predicted-not-taken branches. |
| `core/branch_unit.sv` | Returns carried checkpoint and identity tags on resolved-branch feedback; asserts PC/tag ownership. |
| `core/issue_read_operands.sv` | Changes two fixed-width zero initializers to type-safe `'0` so the widened packed prediction record passes unchanged. |
| `Bender.yml` | Registers `gshare_sgf.sv`. |
| `Flist.ariane` | Registers `gshare_sgf.sv`. |
| `core/Flist.cva6` | Registers `gshare_sgf.sv` in the full-core Verilator source list. |

No functional edits were required in `id_stage.sv`, `decoder.sv`,
`scoreboard.sv`, `issue_stage.sv`, or `ex_stage.sv`; their existing packed-record
path carries the added fields. No pipeline stage, execution behavior, BTB, RAS,
cache, or commit logic was modified.

## Validation collateral

| File | Purpose |
|---|---|
| `verif/sgf_feasibility/.gitignore` | Excludes local unit build and generated disassembly trace. |
| `verif/sgf_feasibility/Makefile` | Builds the predictor unit test with Verilator assertions. |
| `verif/sgf_feasibility/predictor_unit_tb.sv` | Runs 32 transition, lookup, stall, recovery, and priority checks against B and C instances. |
| `verif/sgf_feasibility/core_directed_tb.sv` | Instantiates the actual CVA6/ARIANE wrapper, AXI memory, RVFI adapter, assertions, issue stall, branch/GHR timing probes, and terminal-signature checks. |
| `verif/sgf_feasibility/core_make_images.py` | Generates eight hand-encoded RV64I directed images and expected signatures without a cross compiler. |
| `verif/sgf_feasibility/core_run.sh` | Builds one exact B or C full-core binary with assertions and a source/build-flag hash, then runs one test. |
| `verif/sgf_feasibility/core_run_all.sh` | Runs all eight tests in B and C and invokes architectural comparison after each pair. |
| `verif/sgf_feasibility/core_compare.py` | Compares ordered RVFI rows and terminal signatures. |
| `verif/sgf_feasibility/README.md` | Documents the bounded directed flow and late-fault stop boundary. |

## Resolution-trained performance collateral

| File/directory | Purpose |
|---|---|
| `verif/sgf_feasibility/PERFORMANCE_MODEL.md` | Freezes the resolution-time approximation, matched B/C rules, predictor parameters, correctness requirements, and pilot gate before measurement. |
| `verif/sgf_feasibility/benchmark_perf_tb.sv` | Full-core AXI memory model, marker-delimited counters, RVFI effect trace, eligibility/metadata assertions, and terminal-signature check. |
| `verif/sgf_feasibility/benchmark_run.sh` | Hash-checked B/C Verilator build and single-workload runner. |
| `verif/sgf_feasibility/benchmark_compare.py` | Requires exact B/C RVFI trace, instruction-count, conditional-branch-count, and signature equivalence and calculates MPKI, CPI, and speedup. |
| `verif/sgf_feasibility/benchmarks/` | Pinned RV64 CoreMark and Embench sources, branch-heavy adapter, timing-neutral runtime, linker, build script, source provenance, and expected signatures. |

The fixed performance configurations remain the same predictor: 64 two-bit
counters initialized to `01`, six history bits, and `PC[6:1] XOR GHR` indexing.
Only `SGF_SPECULATIVE=0/1` differs. No retirement-time training or rollback
state was added.

## Reproducibility artifacts

[`cva6_feasibility/source_manifest.json`](cva6_feasibility/source_manifest.json)
contains SHA-256 hashes for all 59 modified/new source, validation, benchmark,
and characterization files.
[`cva6_feasibility/tracked_changes.patch`](cva6_feasibility/tracked_changes.patch)
captures tracked diffs; [`cva6_feasibility/source_snapshot/`](cva6_feasibility/source_snapshot/)
contains the complete new/modified source set; and
[`cva6_feasibility/logs/`](cva6_feasibility/logs/) contains directed and
performance B/C logs. Large generated RVFI traces remain in the isolated
checkout and are not duplicated into the main workspace.

The preservation audit checks 593 files that predated this task. It reports no
changed or missing file in the custom-core workspace:
[`preservation_check.json`](cva6_feasibility/preservation_check.json). A fresh
post-performance audit produced the same result. No canonical custom-core RTL
was changed. The bounded four-workload pilot and its automatically gated
ten-workload extension ran only in the isolated CVA6 checkout.

## Size and boundary

The functional path is a small frontend/metadata extension: one predictor
module, fields in two packed records, instruction-queue storage, and resolution
feedback. The verification collateral is intentionally larger because it
builds the actual core and proves instruction identity.

This inventory does not contain a retirement or rollback implementation. The
late-fault test proves that such additional state is required before the design
can satisfy the universal rule that a branch later killed by an older exception
never touches predictor state. The performance experiment instead uses the
documented, matched resolution-time update approximation and makes no
retirement-precision claim.

## Characterization-only collateral

| File | Purpose |
|---|---|
| `verif/sgf_feasibility/characterization_monitor.svh` | Passive per-branch B/C reference lookups, same-active-PHT shadow, exact dynamic age/depth, counter/index capture, miss classification, and sequence-tagged retirement/kill tracking. |
| `verif/sgf_feasibility/characterization_analyze.py` | Validates 7,712,460 raw events, applies frozen bins/denominators, and produces the requested detailed and summary CSVs. |
| `verif/sgf_feasibility/benchmark_perf_tb.sv` | Includes and finalizes the observer only when `SGF_CHARACTERIZATION` is defined; the architectural trace covers reset through the terminal signature. |
| `verif/sgf_feasibility/benchmark_run.sh` | Adds `CHARACTERIZE=1` build selection and a per-workload raw event path. |
| `verif/sgf_feasibility/PERFORMANCE_MODEL.md` | Documents the passive comparison views and resolution-trained interpretation. |

No core or predictor RTL was changed for characterization. The instrumented
ten-workload B/C runs reproduce every prior cycle and miss count, and all ten
ordered RVFI trace pairs are byte-identical. Raw event files remain in the
isolated checkout; hashes, source snapshots, the equivalence log, and the
analysis contract are in
[`cva6_characterization_artifacts/`](cva6_characterization_artifacts/).

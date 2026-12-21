# SGF factorial-ablation run audit

## Scope

This audit identifies the existing portable 6/7/8-stage custom-core evaluation
path and the controls needed to keep A and D canonical.  It did not modify RTL,
benchmark images, canonical results, or testbenches.

## Canonical harness and run matrix

The portable evaluator is `scripts/run_sgf_evaluation.py`, using the common
`tb/sgf_evaluation_tb.sv` harness.  It compiles one executable per
stage/design pair and supplies the DUT top through `DUT_MODULE`.

| Stage | A canonical top | D canonical top | Predictor source |
|---:|---|---|---|
| 6 | `rv32i_pipeline_top` | `rv32i_pipeline_sgf_top` | `rtl/branch_predictor.sv` / `rtl/branch_predictor_sgf.sv` |
| 7 | `rv32i_pipeline_7stage_top` | `rv32i_pipeline_7stage_sgf_top` | same predictor pair |
| 8 | `rv32i_pipeline_8stage_top` | `rv32i_pipeline_8stage_sgf_top` | same predictor pair |

The original runner's baseline corresponds to A and its `sgf` selection
corresponds to D.  It fixes the shared source membership: 17 common RTL files,
the selected predictor, and stage-specific forwarding/hazard/top files (plus
`pipe_if1_if2` at 7 stages and `pipe_mem1_mem2` at 8 stages).  Reuse that list;
do not glob RTL directories because alternatives with duplicate module names
exist.

The harness is the correct common testbench for all four treatments:

- Instruction and data memories are each fixed at 4,096 words.
- Reset is held for five rising edges.  Completion is the existing stable
  8-byte-PC-region halt rule, followed by ten more edges.
- Every run loads a copied `program.hex` in its private run directory and,
  when present, passes the immutable data image as `+DATA_HEX=<absolute path>`.
- The default simulated limit is 50,000,000 cycles and host timeout is 900 s.
- The benchmark publishes `dmem[0..4]` as cycles, retired instructions,
  conditional branches, mispredictions, and the result word respectively.
  The last field is called `checksum` by legacy CSVs, but is the published
  `dmem[4]` word.  In particular, CoreMark's word is its iteration result, not
  a CoreMark CRC.

The parser is deliberately narrow and should remain so:

```
RESULT cycles=<n> instructions=<n> branches=<n> mispredictions=<n> checksum=<8 hex digits>
```

## Frozen workload set

`benchmarks()` produces exactly these ten images in this source snapshot.  The
canonical assembly copy wins when both `programs/asm` and `programs/embench`
contain a kernel.

| Workload | Program image | Data image |
|---|---|---|
| bench_branch_heavy | `programs/asm/bench_branch_heavy.hex` | none |
| coremark | `programs/asm/coremark_official.hex` | `programs/coremark/data.hex` |
| aha-mont64 | `programs/asm/embench_aha-mont64.hex` | matching `_data.hex` |
| crc32 | `programs/asm/embench_crc32.hex` | matching `_data.hex` |
| edn | `programs/asm/embench_edn.hex` | matching `_data.hex` |
| huffbench | `programs/asm/embench_huffbench.hex` | matching `_data.hex` |
| sglib-combined | `programs/asm/embench_sglib-combined.hex` | matching `_data.hex` |
| statemate | `programs/asm/embench_statemate.hex` | matching `_data.hex` |
| matmult-int | `programs/embench/matmult-int.hex` | none (the companion file is empty) |
| nettle-aes | `programs/embench/nettle-aes.hex` | matching `_data.hex` |

No benchmark build step is part of the portable run.  The factorial runner must
enumerate this function's output once, hash every selected program/data image
into its manifest, and never invoke a compiler or substitute another image.

## Required treatment mapping

At the fixed defaults the two predictor modules use PHT64, six history bits,
BTB32, RAS4, weak-not-taken (`01`) PHT initialization, and two-bit saturating
updates.  D's `CONF_FILTER` default is zero; no `SGF_CONF_FILTER` testbench
define or top-level override may be passed.

| Variant | Prediction history | PHT-update index | Required provenance check |
|---|---|---|---|
| A | baseline resolved GHR | live resolution-time GHR | compile the unmodified baseline predictor/top pair |
| B | resolved/non-speculative GHR | carried prediction-time checkpoint | use checkpoint-capable existing SGF forwarding, but disable speculative history advance/recovery only in the isolated predictor snapshot |
| C | SGF speculative GHR and existing recovery | live resolution-time GHR | use the existing SGF checkpoint-capable top, but select live history only for PHT indexing in the isolated predictor snapshot |
| D | SGF speculative GHR and existing recovery | carried prediction-time checkpoint | compile the unmodified SGF predictor/top pair; `CONF_FILTER=0` |

There is a structural fact to retain in the study documentation: current D tops
already carry four six-bit checkpoint registers from fetch through EX2, whereas
A tops do not.  B and C therefore need isolated snapshot top/source selection
that reuses the *existing* SGF checkpoint wires and registers; this is not
authorization to alter pipeline stage boundaries, hazards, redirects, branch
events, BTB/RAS behavior, or checkpoint placement.  A and D themselves should
be compiled from the byte-identical canonical source paths above.  A full
source-hash manifest and an after-run audit are the direct way to substantiate
that claim.

## Recommended implementation and commands

`results_new/parameter_sweep_study/run_sweep.py` is the closest existing
pattern.  It snapshots sources into a study-owned directory, compiles snapshots
with Verilator, maintains compile/run identity hashes, records raw logs, checks
canonical PHT64/history6/BTB32 results against
`results_new/results_verilator.csv`, and verifies that its canonical input
sources remain unchanged.  A factorial runner should use the same isolation
model, with one configuration and four labels `A`, `B`, `C`, and `D`:

```bash
python3 results_new/sgf_factorial_artifacts/run_factorial.py \
  --backend verilator --jobs 4 --max-cycles 50000000 --timeout 900
```

The exact existing canonical commands, useful as independent reproduction
checks before/after the factorial run, are:

```bash
python3 scripts/run_sgf_evaluation.py --backend verilator --resume --jobs 4
python3 scripts/run_sgf_evaluation.py --backend both --resume --jobs 4
```

The first produces the 60-row canonical Verilator matrix.  The second performs
the full 60-configuration dual-simulator comparison if run without a workload
filter; it writes 120 simulator-tagged rows and fails on any mismatch in
cycles, instructions, branches, mispredictions, or result word.  Existing
repository evidence already establishes exact Icarus/Verilator equality for all
60 canonical configurations: `results_new/results.csv` and
`results_new/results_verilator.csv` match, while
`results_new/simulator_crosscheck.csv` retains a four-workload explicit dual
run.

For the new 120-run factorial matrix, Verilator is practical as the primary
full sweep: the parameter study already executed a much larger 900-run
Verilator matrix with this harness.  A full Icarus sweep is mechanically
supported by the same compile flags and should be attempted if wall-clock
budget permits.  At minimum, cross-check all four treatments at every stage on
the four workload set that exercises both heavy control flow and low-miss code:

```bash
bench_branch_heavy coremark huffbench crc32
```

That is 48 Icarus configurations and 48 matched Verilator configurations.  The
comparison must demand exact equality of all five published words across tools,
not merely functional result equality.  If a full Icarus run is completed,
report it as 120/120 configurations; if only the practical subset completes,
state the workload set and count explicitly.

Current local tools are Icarus 13.0 and Verilator 5.052.  Both are installed.

## Validation contract

For every `(stage, workload)` group, require all four variants to agree on:

1. `instructions` (retired instruction count),
2. `branches` (conditional-branch population), and
3. `checksum` / published `dmem[4]` result word.

The existing runner makes precisely those three pair checks.  Generalize it
from A/D to all four variants, both against A and pairwise, so a broken B/C
cannot be masked by a matching selected pair.  Any zero instruction or branch
counter, missing RESULT line, timeout, or invalid publication is fatal.

For canonical reproduction add a stricter reference check:

- A must equal `results_new/results_verilator.csv` at every workload/stage in
  **cycles, instructions, branches, mispredictions, and checksum**.
- D must equal the same canonical table in all five fields, with
  `CONF_FILTER=0` confirmed from snapshot/elaboration provenance.

The new CSV should include raw `cycles`, `instructions`, `branches`,
`mispredictions`, `cpi = cycles/instructions`,
`mpki = 1000*mispredictions/instructions`, `checksum`, treatment label,
stage, workload, backend, and identity/source hashes or a manifest reference.
Only the requested results file needs the primary measurements; raw logs,
snapshot diffs, source/image manifest, and validation JSON belong under
`results_new/sgf_factorial_artifacts/`.

## Canonical source fingerprint at audit time

Repository HEAD was `8a5296c67ff3bc5e025b548ee0c80782f1cf7bd7`.
The current SHA-256 values of the canonical A/D predictors, tops, harness, and
runner were captured before the factorial implementation:

| Path | SHA-256 |
|---|---|
| `rtl/branch_predictor.sv` | `e41d5cb9c8caa1cc89dc3ab04dee4b65f4d5dd2c4cfc774b90e299a7ba01aa39` |
| `rtl/branch_predictor_sgf.sv` | `fad984bffeb840f647e8f40c5d9299ed07067eff9647e0433fe0cd4ed05e66d1` |
| `rtl/rv32i_pipeline_top.sv` | `3a5399757f39b41a7a7cce01b6c2b2900202a68ca22fc0f14feaa817b203488b` |
| `rtl/rv32i_pipeline_sgf_top.sv` | `b6b664080fd6ccd76c051f024e79acc0c38c0e9556887efe9108543860dd093c` |
| `rtl_7stage/rv32i_pipeline_7stage_top.sv` | `0d130b4608754f02fbfd302af82181a307e3dda7d395ee2ddc8cd831ac96728d` |
| `rtl_7stage/rv32i_pipeline_7stage_sgf_top.sv` | `011c7b311dcf985ae8fd6ecaa3e7be12d94956510c152d3badc868a7c7d2f8ea` |
| `rtl_8stage/rv32i_pipeline_8stage_top.sv` | `00744ad6f66767675a8923e9cb6a81fc40bd7a477ee70f3667c5edf4e99685b1` |
| `rtl_8stage/rv32i_pipeline_8stage_sgf_top.sv` | `8cff85004847132ba5986cf674e321111526fb651a69ea3581bd65501278360d` |
| `tb/sgf_evaluation_tb.sv` | `0186dd4f9778bfb3bb91d0d8fe00931d6537963c57e4688451d12080ce4a221a` |
| `scripts/run_sgf_evaluation.py` | `1d41bd5fd3ba19b614a7157e762e12b67dbd7008773ab43c954e71a6ea427e00` |

This audit does not establish formal architectural equivalence or compare all
memory state.  Its available functional contract is the intentionally published
instruction count, conditional-branch count, and result word, supplemented by
the exact canonical A/D performance tuple and requested cross-simulator checks.

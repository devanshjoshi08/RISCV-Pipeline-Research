# RSD branch prediction experiments

[Dashboard](DASHBOARD.md) · [E18–E30 decision](DISCOVERY.md) · [Earlier decision](DECISION.md) · [Research plan](PLAN.md) · [Earlier results](RESULTS.md) · [Literature](literature/literature.md) · [Workloads](workloads/README.md)

This worktree is isolated on research/ooo-branch-memory. All new work is under research/rsd. The [archived pilot](preliminary/README.md) remains byte-preserved. No FPGA toolchain is needed.

## Fixed-width history study

The [new research record](DISCOVERY.md) covers E18–E30. [Reproduction and logs](discovery/README.md), [proof](proof/README.md), [SystemVerilog](synthesis/phase.svh), [RSD table](e24/Table.sv), [per-program results](discovery/programs.csv) and [independent check](audit/e30.md) are available. Prefer the corrected E27–E30 comparison when discussing processor performance. The previous branch and memory investigation remains intact.

## Quick checks

Run from this directory with Python 3.11 or later and checks enabled.

```sh
bash check.sh
```

This verifies both digest lists and the [discovery analyses](discovery/check.sh), regenerates the E1 to E17 analyses, and [reads the raw archive](audit/check_archive.py) without extracting it. The check verifies successful exits and register dump structure for 2,085 run directories. For 1,396 E12 to E17 runs it also checks the stored input digests, total cycles and retired instruction counts against the archived tables or trace extracts. The check runs offline with the Python standard library including lzma.

See the [decision record](DECISION.md), [memory training precedents](literature/priority.md) and [branch predictor precedents](literature/branch-alternatives.md) for the interpretation and open questions.

## Rebuilding the evidence

Use `bash replay.sh`. This creates fresh temporary build directories and prints their paths. Use a temporary path without spaces. The dependencies used here were Git, GNU Make, Clang, Verilator 5.052, riscv64-elf-gcc 16.2 with binutils, curl, Python and Unicorn 2.1.4. Set UNICORN_PYTHON to an interpreter with Unicorn if needed. Set JOBS to control concurrency. Network access is used to fetch RSD revision 3ac575a1b997d826173ef9e7c890a5a1a1a94f32 and Embench-IoT revision 09c2ed8c3b7008c95d08b038de4a3f6dc103ed70. Simulator builds disable waveform generation and retain assertion checking. Run with default diagnostic environment flags. Retain raw scratch logs for the raw-output auditors.

The first script prints a working directory for E1 to E11 and a separate build directory for R0. Pass them in that order, as absolute paths, to the second script. For example, from this directory in Bash with a fresh log file, run

```sh
set -euo pipefail
log=$(mktemp)
bash replay.sh | tee "$log"
prior=$(sed -n 's/^Working directory //p' "$log")
base=$(sed -n 's/^New build and logs will remain in //p' "$log")
bash extensions.sh "$prior" "$base"
```

A [clean end-to-end replay of R0 through E11](logs/replay-full.log) passed, including the six plain-RSD comparisons. E12 to E17 were executed and audited in stages. The combined extension script and nested E12 wrapper have been syntax checked. They have yet to run start to finish as single commands. Rechecking the E14 runner after adding E17 initially returned identical values in a different order. Restoring the earlier order reproduced all eight E14, E16 and E17 tables byte for byte.

The [compressed archive](logs/raw-runs.tar.xz) contains the fresh R0 through E11 replay and the original E12 through E17 simulator outputs. [Packing](audit/archive_logs.py) and [readback](audit/verified-archive.txt) preserved the complete simulator log, final registers, serial output and hash of the exact input image for each run. The simulated workload binaries are rebuilt from pinned sources. The raw logs contain host timing and scratch paths, so future logs will differ in those fields. The event traces have the original simulator logging limits. The 2,085 records include repeated controls, with one archived execution per directory. They do not represent independent workloads.

To inspect the six-bit corrected sort trace from E15 without a build, run

```sh
tar -xOf logs/raw-runs.tar.xz e15/6_correct/sim.log | grep -E '^(OVERRIDE|APPLIED|Elapsed cycles)'
```

## Experiment index

| Stage | Data or code | Purpose |
|---|---|---|
| R0 | [Reproduction](logs/reproduce.log), [audit](audit/README.md) | Rebuild the pilot before extending it |
| E1, E6 | [Call controls](experiments/E1/summary.csv), [retired-instruction controls](experiments/E6/summary.csv) | Move one training write |
| E2 | [Workloads](workloads/runs.csv), [single-index controls](workloads/suppress.csv) | Independent embedded kernels, Unicorn and negative checks |
| E3, E4 | [Sort](experiments/E3/summary.csv), [embedded](experiments/E4/summary.csv), [corrected](experiments/corrected/summary.csv) | Ignore initial tagged rows in E3 and E4 |
| E5 | [Seeds](experiments/seeds.csv), [measurements](experiments/E5/summary.csv) | Four input variants |
| E7 | [Event trace audit](audit/E7.md) | Which memory operations were discarded |
| E8 | [Gate audit](audit/e8.md), [RTL](experiments/redirect.patch) | Selective and blind suppression |
| E9 | [Layout audit](audit/verified-e9.txt), [comparisons](audit/analysis.txt) | Three alternate offsets per image |
| E10, E11 | [Jump controls](audit/jump_analysis.txt), [lane controls](audit/lane_analysis.txt) | Separate jump handling from history selection |
| E12 | [Training and branch counts](e12/README.md), [cohort selection](holdout/SELECTION.md) | Match service rate and control counter freshness and provider choice |
| E13 | [Memory policy interaction](e13/README.md), [raw check](audit/verified-e13.txt) | Four branch predictors crossed with nine memory policies |
| E14 | [Tournament](e14/README.md) | Introduce a competitive 4,096-bit hybrid |
| E15 | [Single prediction](e15/README.md), [raw check](audit/verified-e15-raw.txt) | Correct one chosen prediction, then restore memory state |
| E16 | [Layout sensitivity](e16/README.md) | Repeat the five branch models at three further offsets |
| E17 | [Component selection](e17/README.md), [raw checks](audit/verified-banks.txt) | Force each bank, separate jumps and vary memory retention |

The logs retain a scratch-directory name collision, the first E5 parser failure (extra FP state in the simulator dump) and the first E9 parser failure (hexadecimal prefix). The final parser checks the integer register values, PC and all unused floating-point registers. E5 reused completed cases and E9 restarted in a fresh directory. Corresponding recheck logs are archived. The simulator counters in compact event summaries are capped for some training traces. E8 and E9 raw-log audits checked for missing requests. Do not infer frequency from truncated trace lengths.

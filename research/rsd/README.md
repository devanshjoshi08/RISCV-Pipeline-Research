# RSD branch prediction experiments

[Dashboard](DASHBOARD.md) · [Research plan](PLAN.md) · [Results](RESULTS.md) · [Literature](literature/literature.md) · [Workloads](workloads/README.md)

This worktree is isolated on research/ooo-branch-memory. All new work is under research/rsd. The [archived pilot](preliminary/README.md) remains byte-preserved. No FPGA toolchain is needed.

## Quick checks

Run from this directory with Python 3.11 or later and checks enabled.

```sh
bash check.sh
```

This checks the recorded file digests, reproduces the original event classification for E7, derives the E1 to E9 comparison tables, cross-checks E10 and E11 controls and regenerates the two later summaries. It does not simulate a processor.

## Rebuilding the evidence

Use `bash replay.sh`. This creates fresh temporary build directories and prints their paths. Use a temporary path without spaces. The dependencies used here were Git, GNU Make, Clang, Verilator 5.052, riscv64-elf-gcc 16.2 with binutils, curl, Python and Unicorn 2.1.4. Set UNICORN_PYTHON to an interpreter with Unicorn if needed. Set JOBS to control concurrency. Network access is used to fetch RSD revision 3ac575a1b997d826173ef9e7c890a5a1a1a94f32 and Embench-IoT revision 09c2ed8c3b7008c95d08b038de4a3f6dc103ed70. Simulator builds disable waveform generation and retain assertion checking. Run with default diagnostic environment flags. Retain raw scratch logs for the raw-output auditors.

The simulations and checks were run in stages. The combined replay script has been syntax checked and has not yet been run start to finish as one command. Raw simulator directories are temporary. The repository retains source, patches, deterministic CSVs, selected traces, completion logs and audits. Rebuilding regenerates the bulky raw outputs.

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

The logs retain a scratch-directory name collision, the first E5 parser failure (extra FP state in the simulator dump) and the first E9 parser failure (hexadecimal prefix). The final parser checks the integer register values, PC and all unused floating-point registers. E5 reused completed cases and E9 restarted in a fresh directory. Corresponding recheck logs are archived. The simulator counters in compact event summaries are capped for some training traces. E8 and E9 raw-log audits checked for missing requests. Do not infer frequency from truncated trace lengths.

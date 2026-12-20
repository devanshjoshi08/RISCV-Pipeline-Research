# Sensitivity to GCC optimization

Changing GCC from `-O2` to `-Os` reduced E23's geometric-mean cycle saving from **2.031% to 0.835%** on the same eight programs. The median saving fell from 0.641% to 0.185%. Both builds had five wins, two exact ties and one regression. This is a sensitivity check on eight already observed inputs.

[Protocol](DESIGN.md) · [Per-program comparisons](pairs.csv) · [Aggregate](aggregate.csv) · [All alternate counters](summary.csv) · [Original counters](../e23/unseen23.csv)

| Kernel | O2 cycle change | Os cycle change | Os direction misses, raw → E23 |
|---|---:|---:|---:|
| bubblesort | +0.178% | −0.017% | 957 → 953 |
| ctl-stack | 0 | +0.034% | 334 → 352 |
| cover | −7.354% | 0 | 4 → 4 |
| duff | −4.943% | −4.498% | 645 → 21 |
| expint | −1.185% | −0.874% | 1,012 → 451 |
| recursion | 0 | 0 | 369 → 369 |
| stringsearch1 | −2.559% | −0.891% | 1,940 → 1,795 |
| qrduino | −0.097% | −0.353% | 17,314 → 17,265 |

Each change compares ct31 with ct30 in the same image, computed as 100 × (phase cycles / raw cycles − 1). Negative changes favor phase. Mean direction misses per thousand instructions dropped by 0.925 at O2 and 0.428 at Os. Cycle changes also reflect frontend and memory effects. For example, the Os stringsearch1 run had 145 fewer retired direction errors and 637 fewer decode flushes.

**The largest original gain depends on generated code.** In cover, GCC 16.2.0 at Os replaced the three repeated switch loops with immediate additions of 120, 50 and 10. The 686 calls remain, while dynamic instruction count fell from 393,038 to 21,037. Only the wrapper's conditional site remained. The cover comparison stays in the aggregate. Omitting each build's best case leaves 1.246% savings for O2 and 0.301% for Os. Omitting both cover and duff from both builds leaves 0.616% and 0.351% respectively. These are concentration checks, with no change to the primary sample.

## Validation and files

[Preparation](prepare.py) changes one flag in the [existing builder](../unseen/prepare.py). It uses the original kernels, inputs, upstream verification and repetition counts. Each [alternate image](manifest.csv) produced a [fresh successful reference](reference.csv) and rejected a one-bit fault. The independent [opcode pass](branches.csv) checks the same emulator. All [attempts](attempts.csv) succeeded. The [runner](../e22/run.py) validated both raw and E23 runs against the references for all eight binaries. Checks include image hashes, integer registers, exit PC, committed instruction and control-transfer counts, active model and update accounting. These measurements use the E23 simulation with C++ table calls at a common registered deadline. Compiler options can affect both code shape and addresses. No FPGA clock or throughput comparison follows.

The [build log](build.log), [run log](runs.log) and [full simulator text and register dumps](rtl-logs.tar.xz) preserve the original evidence. The archive contains one folder per program and mode. The [archive script](archive.py) checks the packed bytes against every original. For this run the scratch path was `/tmp/rsd-lengths-e23/compiler` with `batch` and `runs` subdirectories. The E23 checkout was `/tmp/rsd-e18/e23a`, with simulator SHA-256 `dcd08e412f4d0de7c08da6ae4ae3d3d39f80077c27b714cfd9bfae7daa6b7130`.

## Reproduction

Follow the [unseen build setup](../unseen/README.md) for the RV32 multilib compiler, Python with Unicorn, and a stock Processor tree. Use [the E23 build](../e23/build.sh) for the experimental simulator. Set PROCESSOR to the absolute path of the stock Processor directory and CORE to the built E23 checkout root. From this directory run

```sh
work=$(mktemp -d /tmp/rsd-lengths-compiler-XXXXXXXX)
sh reproduce.sh "$PROCESSOR" "$CORE" "$work"
riscv64-elf-objdump -d "$work/batch/cover.elf" | sed -n '/<swi120>:/,/<initialise_benchmark>:/p'
```

The [reproduction script](reproduce.sh) uses two simulation jobs, checks newly generated references, simulator summaries and [paired scores](score.py) against the recorded CSVs, and retains fresh logs in the scratch folder. Execution time and absolute paths in logs can change. A second clean Os build reproduced all eight binaries, ROMs, hex images, register files and reference CSVs byte for byte.

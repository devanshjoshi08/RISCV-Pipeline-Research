# E2 · Five embedded workloads on RSD

**The sorting crossover did not recur in any of the five programs.** All 20 simulations passed their self-check and matched an independent RV32 emulator. Six active history bits reduced total cycles on three programs and increased cycles on two. The same three won with the memory dependence table held empty. With only one binary and one bundled input per program, these differences describe the measured cases.

| Kernel | Work per run | Adaptive, 10 bits | Adaptive, 6 bits | Change | Fixed empty, 10 bits | Fixed empty, 6 bits | Change |
|---|---|---:|---:|---:|---:|---:|---:|
| edn | 6 DSP passes | 172,091 | 172,318 | +0.1319% | 183,767 | 184,275 | +0.2764% |
| matmult-int | 3 matrix products | 260,694 | 260,696 | +0.0008% | 260,694 | 260,696 | +0.0008% |
| statemate | 180 state-machine passes | 124,750 | 121,927 | −2.2629% | 124,750 | 121,927 | −2.2629% |
| sglib-combined | 2 passes through arrays, lists, trees and queues | 405,887 | 370,835 | −8.6359% | 425,724 | 391,691 | −7.9941% |
| huffbench | 1 Huffman encode/decode | 377,771 | 377,617 | −0.0408% | 379,069 | 376,981 | −0.5508% |

Change is 100 × (six-bit cycles / ten-bit cycles − 1). The same image ran from reset in all four conditions per row. The history mask and memory controls follow [the preliminary methods](../preliminary/Methods.md) with the normal prediction-time counter update.

- **sglib-combined** showed the largest advantage for six bits. Adaptive runs had 10,870 versus 13,404 backend branch recoveries and 7,185 versus 11,688 decode flushes. Most of the cycle advantage persisted with memory learning suppressed.
- **huffbench** merits a closer test. With adaptive memory prediction, six bits saved just 154 cycles despite 20 more backend branch recoveries. Both histories requested index 528, while six also requested 581 and 424. With training blocked, six saved 2,088 cycles. These differences motivated the two single-entry interventions below.
- **edn** had five memory recoveries with either adaptive setting, rising to 516 and 521 with learning blocked. **matmult-int** and **statemate** had zero recorded memory recoveries and no change in total cycles when learning was blocked.

The [huffbench load trace](huffbench_loads.txt) matches each observed index to one executed PC using RSD’s [index function](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/Scheduler/SchedulerTypes.sv#L423-L441) and the default 1,024 entries. Index 528 maps to the frequency update at `0x1840` (500 executions), 581 to `0x1914` after the call to `heap_adjust` (31), and 424 to `0x16a0` in that function (94). The trace counts architectural instructions in Unicorn. Speculative RSD events could have different origins.

## Targeted follow-up on huffbench

The [six follow-up simulations](suppress.csv) tested one training gate at a time while the rest of the table learned normally. The native controls reproduced both original runs. None of the ten-bit runs requested either target, so they provide a check that an unused gate leaves execution unchanged.

| Training blocked | Ten-bit cycles | Six-bit cycles | Six-bit lead | Six-bit requests blocked |
|---|---:|---:|---:|---:|
| None | 377,771 | 377,617 | 154 | 0 |
| 581 only | 377,771 | 376,808 | 963 | 2 |
| 424 only | 377,771 | 377,617 | 154 | 1 |

Blocking 581 saved 809 cycles (0.214%) with six bits even though memory recoveries rose from six to seven. Backend branch recoveries fell from 9,807 to 9,693 while decode flushes rose from 3,004 to 3,112. Training at 424 occurred four cycles later. The intervention measures the total effect of suppressing 581 in this run, including changes to later execution. A direct stall cost cannot be inferred. Blocking 424 alone left cycle counts unchanged. Both targets were selected after reviewing this input, so this test remains exploratory.

## Inputs and checks

The [Embench-IoT source](https://github.com/embench/embench-iot/tree/09c2ed8c3b7008c95d08b038de4a3f6dc103ed70) is pinned by commit and archive digest. [run.py](run.py) extracts only the selected sources and support files. The kernel files remain unchanged. Each driver initializes the upstream benchmark once, calls `benchmark_body(1, repetitions)` and checks that `verify_benchmark(result)` returns exactly 1. Repetition counts were chosen before RSD simulation to keep instruction counts similar. There is no separate warm-up. These are shortened experiments with the bundled inputs, outside the official Embench scoring procedure. [runtime.c](runtime.c) supplies three freestanding byte routines.

[Unicorn checks](reference.csv) count dynamic instructions from the first instruction of the benchmark body through its return, including callees. Each body accounted for 84–99% of instructions. The reference also checks the two arguments on entry. As a negative control in a separate emulation, flipping one bit in the first byte of each named output immediately on return made all five verifiers reject the result. Positive runs must return `0x600d0001`. Each RSD run must match Unicorn on all 32 final integer registers, exit PC `0x1004` and committed instruction count, counting the first instruction at the exit loop. These checks leave intermediate memory contents and internal timing unverified.

[All runs](runs.csv) include cold startup and verification. The `main_*` measurements use retirement markers at `0x1008` and `0x100c`, excluding early loader work but retaining initialization and verification. [Compact evidence](evidence.txt) records simulator counters, settings, markers, register dumps and memory training requests. The log for each run is named by program, active history bits and the frozen flag. In the fixed-empty condition the memory dependence predictor ignores training requests, with ordering checks and recovery still enabled. The `md_requests` field shows index@cycle for the first 20 request cycles logged by the probe, or fewer when the run generated fewer requests. A request can occur without a recovery. Backend branch recoveries cover multiple event types and cannot directly measure conditional direction accuracy.

## Reproduction

Use the final diagnostic processor build from [the preliminary reproduction](../preliminary/reproduce.sh) after both patches and all memory controls pass. Set `R0` to the temporary build directory printed by that script. Run these commands from this directory with curl, Python 3.12, Unicorn 2.1.4, riscv64-elf-gcc 16.2.0 and GNU binutils 2.47.20260726 available. Compiler changes can alter code addresses and the comparisons.

```sh
work=$(mktemp -d /tmp/rsd-workloads.XXXXXXXX)
python3 -m venv "$work/venv"
"$work/venv/bin/python" -m pip install unicorn==2.1.4
"$work/venv/bin/python" run.py "$R0/src/Processor" "$work"
"$work/venv/bin/python" huffbench_loads.py "$work" > "$work/huffbench_loads.txt"
for file in runs.csv reference.csv evidence.txt huffbench_loads.txt; do
    cmp "$file" "$work/$file" || exit 1
done
```

Add `--prepare` to rebuild the images and run only the reference checks. A second preparation in a fresh output directory produced identical hex files and reference CSV. The full command launches at most two simulator processes and retains raw logs in the scratch directory. Codex prepared this experiment and analysis for human review.

## Reproduce the targeted follow-up

After the main run, build the [E1 diagnostic processor](../experiments/build.sh) in a fresh directory, or use the existing E1 build. The following commands run six simulations serially.

```sh
bash ../experiments/build.sh "$work/e1"
"$work/venv/bin/python" suppress.py "$work/e1/Processor" "$work"
cmp suppress.csv "$work/suppress/suppress.csv"
cmp suppress.txt "$work/suppress/suppress.txt"
```

[The runner](suppress.py) checks native runs against the original E2 cycle, instruction and event counts. It requires every non-target request to appear in the same order as an applied write at the same cycle, retired count and index, with no synthetic writes or clearing. The request limit is 40 and the runner rejects a log reaching that limit. The E1 probe labels request and applied cycles starting at one, one higher than the corresponding E2 `MD_EVENT` labels. The [compact logs](suppress.txt) retain both the requests and the writes. All six register dumps, exit PCs and instruction counts are checked directly against the same [Unicorn reference](reference.csv). To recheck existing simulator logs, append `--read-existing` to the Python command.

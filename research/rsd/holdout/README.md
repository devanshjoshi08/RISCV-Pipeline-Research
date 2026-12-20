# Six additional Embench-IoT kernels

[The selection](SELECTION.md) was recorded before compilation. All six first choices passed on the first build and retained the initial repetition counts. No build, verification or corruption-test failures occurred during preparation. No fallback was needed. The [image digests](manifest.csv) and [RV32 reference outputs](reference.csv) were saved before the RTL handoff. A second build in a clean directory reproduced all six binary, ROM, hex and register files and both CSVs byte for byte.

| Kernel | Repeats | Total instructions | Body instructions | Body share | Conditional branches | Branch share of body | Distinct sites |
|---|---:|---:|---:|---:|---:|---:|---:|
| depthconv | 48 | 110,697 | 105,956 | 95.7% | 13,874 | 13.09% | 9 |
| ud | 96 | 148,152 | 140,965 | 95.1% | 22,562 | 16.01% | 21 |
| tarfind | 4 | 220,246 | 191,914 | 87.1% | 42,412 | 22.10% | 18 |
| slre | 8 | 197,763 | 196,099 | 99.2% | 34,770 | 17.73% | 99 |
| nsichneu | 64 | 126,090 | 124,437 | 98.7% | 40,002 | 32.15% | 627 |
| picojpeg | 1 | 583,277 | 573,487 | 98.3% | 56,332 | 9.82% | 142 |

The counts come from Unicorn. The body includes the dynamic call to `benchmark_body` and its callees. Conditional branches are instructions with opcode `0x63` within this interval. Distinct sites count the executed branch addresses. This measure characterizes the workload mix and says little about prediction difficulty. In particular, nsichneu has many sites and repeatedly tests the same initial markings. Tarfind includes archive construction within the measured body.

## Reproduction

Run from this directory with the pinned [RSD processor tree](https://github.com/rsd-devel/rsd/tree/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor) available at `$PROCESSOR`. The build used Python 3.12.13, Unicorn 2.1.4, riscv64-elf-gcc 16.2.0 with RV32IM multilib, GNU binutils 2.47.20260726 and curl. The script accepts a previously downloaded `suite.tgz` in the output directory or retrieves the pinned source and checks its digest.

```sh
work=$(mktemp -d /tmp/rsd-holdout.XXXXXXXX)
python3 -m venv "$work/venv"
"$work/venv/bin/python" -m pip install unicorn==2.1.4
"$work/venv/bin/python" prepare.py "$PROCESSOR" "$work"
```

[The preparation script](prepare.py) follows the [E2 build and verification procedure](../workloads/README.md). It uses the same startup, linker and [byte routines](../workloads/runtime.c). SLRE also uses [freestanding ASCII functions](ascii.c). The original source files, bundled inputs and verifier code remain unchanged. The driver runs initialization once, then calls `benchmark_body(1, repeats)` without separate warm-up and requires `verify_benchmark(result) == 1`. These shortened runs are outside official Embench scoring.

The positive run must return `0x600d0001` in a0. The negative run changes one bit immediately after the body returns, before verification. For tarfind and slre, the returned a0 is the verifier input. The other four cases change the first byte of the named output. All six negative runs returned zero. The per-image `.regs` files contain x0 through x31 and the exit PC `0x1004`. Counts include the first instruction at the exit loop.

These checks cover selected outputs and final architectural state. They leave intermediate writes, timing and RTL behavior to separate checks. Use these workloads as one held-out batch on the same suite and processor family. Once results inform a design change, reserve new programs or inputs to test that revision. Codex prepared these files for human review.

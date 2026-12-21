# Nine additional RV32 functional inputs for SoomRV

Nine of the ten [preselected programs](SELECTION.md) passed the size and correctness checks. They add 4,309,056 retired instructions and 839,676 conditional branches at 601 distinct program and PC pairs. Seven are new freestanding library tests with generated data. Two are previously unused DSP programs from TACLeBench, a suite also present in the earlier 45. Some algorithm classes recur, including compression and parsing. The selection is purposive. The cases do not constitute a random sample or nine independent application suites.

No predictor or RTL output entered input sizing or verification. The [attempts](attempts.csv) retain the sole exclusion. The unmodified filterbank computation exceeded the two-million-instruction limit. An extended count after exclusion found 32,332,217 instructions for one invocation. No replacement was added. All seven generated fixtures fit at their original sizes. The SoomRV cycle limit is checked separately by the RTL runner.

## What executes

| Program | Repetitions | Instructions | Conditionals | Sites | In kernel | Conditionals in kernel |
|---|---:|---:|---:|---:|---:|---:|
| inih | 2 | 368,555 | 81,016 | 69 | 93.14% | 89.85% |
| nanoprintf | 2 | 321,141 | 71,803 | 77 | 87.27% | 82.62% |
| utf8 | 2 | 312,169 | 92,213 | 61 | 78.81% | 76.29% |
| heatshrink | 1 | 369,793 | 75,394 | 51 | 87.63% | 80.19% |
| cobs | 3 | 379,500 | 128,548 | 41 | 75.29% | 75.87% |
| minmea | 1 | 360,089 | 65,006 | 94 | 81.64% | 72.94% |
| cmp | 1 | 356,974 | 47,977 | 55 | 73.05% | 54.45% |
| fft | 1 | 1,539,065 | 232,315 | 83 | 17.36% | 13.23% |
| iir | 108 | 301,770 | 45,404 | 70 | 68.71% | 65.41% |

The [manifest](manifest.csv) covers the complete image, including reset, initialization, soft-float routines, drivers, output checking and the first terminal jump. The [audit](audit.csv) separates 2,508,664 instructions and 494,421 conditionals inside selected calls. Each interval starts at a function in the [entry list](qa.py) and ends immediately before the caller resumes. This includes callbacks and callees. UTF-8 code inlines into the inner driver, so its interval includes the entire inner driver. The broader body interval in [attempts.csv](attempts.csv) also includes setup and repetition. The [site table](sites.csv) contains the whole-image dynamic counts, taken counts and targets, independent of prediction.

**FFT has substantial initialization cost.** Its [initializer](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/kernel/fft/fft.c#L251-L301) converts 1,024 floating-point inputs into fixed-point data using software arithmetic. Only 267,207 instructions and 30,727 conditionals fall inside fft_main. IIR repeatedly runs the same four zero-initialized biquads. Each other repetition also uses the same input. The repetition count is the smallest positive number reaching 300,000 total instructions, estimated from one and two iterations and checked exactly. The cap is 128.

## Fixtures, checks and notices

[Source hashes](sources.csv) identify the 24 upstream files, including license notices. The builder downloads only those files at the pinned revisions into scratch. The [generator](data.py) computes all seven fixture arrays and expected output data offline. This folder contains the local drivers and verification metadata. Upstream code, compiled images and traces remain in scratch.

| Source and terms | Local check per work unit |
|---|---|
| [inih, BSD](https://github.com/benhoyt/inih/blob/523093ea012a3591550a676f9d811557a1243ee0/LICENSE.txt) | [Capture](inih.c) section, key and value bytes for 120 settings with varying separators and comments. |
| [nanoprintf, 0BSD or Unlicense](https://github.com/charlesnicholson/nanoprintf/blob/149b8fedaa4d2670059c052537c8ec3bbabafd02/nanoprintf.h) | [Render](nanoprintf.c) 96 integer and string records and compare every byte with Python formatting. |
| [utf8.h, public domain](https://github.com/sheredom/utf8.h/blob/470c80dabf32bbb92ec98aa8efe423f72c2d877e/utf8.h) | [Validate](utf8.c) 1,800 mixed Unicode scalars and four malformed strings. Check each decoded scalar against its Python value. |
| [heatshrink, ISC](https://github.com/atomicobject/heatshrink/blob/7d419e1fa4830d0b919b9b6a91fe2fb786cf3280/LICENSE) | [Stream](heatshrink.c) 1,152 generated literal and reference tokens through a static decoder with 8-bit distance and 4-bit length. Compare every output byte. |
| [cobs-c, MIT](https://github.com/cmcqueen/cobs-c/blob/a0f44d31e243e9c3d605ba9b7fe5e4c30d655384/LICENSE.txt) | [Frame](cobs.c) 5,120 bytes containing zero and long nonzero runs, compare to a separately encoded frame and recover all original bytes. |
| [minmea, WTFPL v2](https://github.com/kosma/minmea/blob/c43c9e7c5ed788122a9d8a5445679e1594f8a030/COPYING) | [Check](minmea.c) the checksum and type of 64 generated NMEA RMC sentences, then compare 12 fields and five decimal scales per sentence. |
| [CMP, MIT](https://github.com/camgunz/cmp/blob/e564b7a06bd39e7ab2f19f9a616a3d268638a88d/LICENSE) | [Read](cmp.c) 560 MessagePack maps with varying integer encodings, check numeric keys and values and exact stream consumption. |
| TACLeBench [FFT](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/kernel/fft/fft.c#L65) and [IIR](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/kernel/iir/iir.c), freely redistributable | The [driver](assemble.py) invokes upstream initialization and computation. It checks the FFT checksum against 3968, the IIR checksum against 400, and all eight IIR state elements against their exact values. The excluded [filterbank](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/kernel/filterbank/license.txt) uses MIT terms. See [Falk et al., WCET 2016](https://doi.org/10.4230/OASIcs.WCET.2016.2). |

## Verification and reproduction

Use a little-endian host with assertions enabled, Python 3.12, Unicorn 2.1.4 with its C headers and shared library, a C11 compiler, curl and the riscv64-elf GCC 16.2.0 toolchain. Set RSD to the root of [this pinned checkout](https://github.com/rsd-devel/rsd/tree/3ac575a1b997d826173ef9e7c890a5a1a1a94f32). Run here. The first command checks the saved tables and regenerated fixture hashes without external packages or downloads. The remaining steps require about 205 MiB of scratch space. Use a fresh scratch directory for each build.

```sh
python3 -B qa.py
scratch=$(mktemp -d)
python3 -B assemble.py "$RSD/Processor" "$scratch"
python3 -B qa.py "$scratch"
"$scratch/work/size_ref" "$scratch/work/filterbank.rom" /dev/null 200000000 | tail -1
```

The [shared builder](../../unseen/prepare.py) compiles for RV32IM with Zicsr and Zifencei, ILP32, strict alignment, -O2, no LTO and linker garbage collection. Local header declarations allow unused hosted functions to be discarded. [Decimal conversion](decimal.c) only supports the nonnegative decimal fields in these fixtures. The linker allows 60 KiB at 0x1000 and 96 KiB static RAM below the 128 KiB stack top. The highest occupied ROM extent including the first 4 KiB was 25,296 bytes. Maximum static RAM was 24,816 bytes. The deepest observed stack was 544 bytes.

The [fault test](../../../extended/prepare.py) uses Unicorn to flip the low bit of the named output immediately after the last benchmark call, before verification. Each accepted image returned 0x600d0001 clean and zero after corruption. This checks detection of one output fault per case. The [SoomRV interpreter](../inputs/reference.c) generates the complete 24-byte retirement records under the [documented CSR assumptions](../inputs/README.md). Its instruction count is two below that of the standalone fault harness because startup skips two floating-point setup instructions. The [independent replay](../inputs/crosscheck.c) checks every PC and instruction, branch outcome, register write and final integer state with Unicorn. It substitutes the SoomRV misa value once per image. The [replay totals](unicorn.csv) include those nine supplied writes among 2,979,876 nonzero destination fields.

The [full input audit](qa.py) checks ELF segments and image hashes, reconstructs RAM from stores, checks every load with a nonzero destination, rejects unwritten RAM reads, and verifies branch targets, static and stack separation, final registers and kernel accounting. The observed runs issued 507,374 loads and 341,358 stores. No conditional target equaled its fall-through address. The output directory for the SoomRV runner is `$scratch/batch` with the `--new-inputs` switch.

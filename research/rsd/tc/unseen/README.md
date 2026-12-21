# Independent RV32 transfer set

**Eleven of the twelve [preselected programs](SELECTION.md) fit the 3-million-instruction bound.** The eleven images execute 8,375,779 instructions, including 1,694,191 conditional branches. The [selection record](SELECTION.md) and [archive pins](sources.csv) precede compilation and emulation. All generated inputs fit without downsizing. The [attempts](attempts.csv) include the exclusion. No replacements were made.

| Program | Invocations | Instructions | Conditionals | Kernel instructions | Kernel conditionals |
|---|---:|---:|---:|---:|---:|
| lift | 2 | 853,060 | 105,465 | 99.28% | 98.71% |
| g723_enc | 2 | 570,227 | 110,399 | 95.63% | 94.77% |
| anagram | 1 | 1,433,209 | 327,089 | 76.49% | 81.47% |
| isqrt | 2 | 779,546 | 140,409 | 99.82% | 99.81% |
| sudoku | 4 | 551,867 | 100,531 | 83.25% | 83.10% |
| qoi | 1 | 797,302 | 123,193 | 85.94% | 69.85% |
| lz4 | 1 | 943,609 | 122,245 | 89.44% | 72.98% |
| puff | 2 | 728,524 | 99,653 | 91.43% | 79.32% |
| jsmn | 1 | 703,126 | 279,211 | 96.80% | 97.39% |
| picohttp | 3 | 500,629 | 153,256 | 95.20% | 96.52% |
| libcsv | 1 | 514,680 | 132,740 | 88.48% | 85.28% |
| **Pooled** | | **8,375,779** | **1,694,191** | **89.95%** | **87.72%** |

The [instruction audit](audit.csv) separates 174,489 instructions before the wrapper, 300,179 in setup and driver work inside it, 7,533,875 in application calls and 367,236 after it. The application calls contain 1,486,229 conditional branches. Each application interval begins at the designated function entry and ends immediately before its caller resumes. The interval includes callees, callbacks and any internal initialization. For TACLeBench the designated function is the program's own `*_main`. For standalone code the [entry list](audit.py) includes compression and decompression, both CSV parsing and finalization, and the Sudoku solver after the shared matrix construction. The [manifest](manifest.csv) reports a broader body interval that also includes setup and driver work. Ratios describe instruction or branch mix. They do not partition cycles.

Five images perform a single invocation. The other six repeat fixed data two to four times, so these are eleven programs with eleven input sets. The generator builds structured test data offline. Each program uses a cold start, one toolchain and one layout. Elevator input is constant. Anagram prepares its dictionary inside the wrapper. The Sudoku solver reuses its constraint matrix. Byte comparisons in the final check account for noticeable branch traffic on QOI, LZ4, puff and libcsv. A claim about application code alone needs separate attribution. These runs use selected functions and custom harnesses without operating-system or file I/O activity.

## Eligibility and checks

- The first LZ4 link exposed an unresolved `memmove` call after GCC lowered a builtin. [The adapter](drivers/lz4.c) now supplies it. Sudoku's first three-invocation calibration reached only 436,987 instructions because the matrix is built once. The frozen four-invocation cap brought it past 500,000. Neither adjustment involved predictor data.
- TACLeBench ammunition exceeded the frozen limit with its original arithmetic test loops. A separate [200-million-instruction diagnostic](oversize.py) validated the full, unchanged workload at [171,224,253 instructions and 19,754,087 conditionals](excluded.csv). It stays outside the cohort and the two tables consumed by the RTL runner.
- [Preparation](prepare.py) checks the archive hashes, compiles against the [pinned RSD startup and memory map](https://github.com/rsd-devel/rsd/tree/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/Verification/TestCode), and reuses the [freestanding reference harness](../../extended/prepare.py). The ISA is RV32IM with Zicsr and Zifencei, ILP32 and strict alignment. GCC uses `-O2`, no LTO, function and data sections, and linker garbage collection. A scratch linker script permits 60 KiB ROM at 0x1000 and up to 96 KiB static RAM below the original 128 KiB stack top. Output buffers written before use bypass the BSS clear. All hardware addresses stay unchanged.
- [Unicorn](reference.csv) checks the final result and rejects a low-bit flip in a named output just after the wrapper returns. A separate [opcode pass](../../e12/count_reference.py) supplies [counts](branches.csv) up to and including the first instruction at 0x1004, excluding that terminal jump from the JAL count. The [host checks](outputs.py) also inspect [actual buffers](outputs.csv) before verification. These use Pillow to decode QOI, a separate raw LZ4 decoder, Python zlib, JSON, CSV and direct HTTP field checks. For lift and G.723 the independent host check uses the same acceptance criterion as upstream. The result hash covers the entire named object, including unused bytes in allocated records under zero-filled Unicorn RAM.
- A [separate RV32 interpreter](rv32.c) executes the observed integer ISA subset with RAM initialized to 0xa5. The [audit](audit.py) reconstructs the ROM from ELF load segments, compares binary, ROM and hex, checks alignment and memory bounds, then checks all 32 registers and conditional, JAL, JALR and instruction totals. The only allowed reads before a first write are 1,174 loads touching one padding byte in libcsv. GCC loads the word containing `csv_parser.options` at 0x1f60 and 0x2190, shifts by four and ANDs with a Boolean. The padding at 0x8001ffb7 is discarded. The audit checks the exact instruction sequences. The interpreter models the startup CSR operations only to the extent observed in this image. It does not model timing, speculation or the RTL.
- The ordered stream digest is SHA-256 over the decimal byte PC, one space, architectural direction 0 or 1, and LF per retired conditional. The optional `--regions DIR` argument to `audit.py` writes one byte per conditional in the same order to `DIR/<program>.phase`. Values 0, 1, 2 and 3 mean before the wrapper, setup and driver, application calls, and after the wrapper, respectively.

## Reproduction

Run [reproduce.sh](reproduce.sh) with an empty scratch directory. It checks every generated CSV against the retained tables. The tested tools were riscv64-elf-gcc 16.2.0, GNU binutils 2.47.20260726, a little-endian C11 compiler (Apple Clang 21), Python 3.12.16, Unicorn 2.1.4, zlib runtime 1.2.12 and Pillow 13.0.0. Compiler and compressor versions can change the byte hashes. The optional third argument points to a cache of `<name>.tgz` archives as named in [sources.csv](sources.csv).

```sh
scratch=$(mktemp -d)
./reproduce.sh "$RSD/Processor" "$scratch/batch" "$scratch/archives"
python3 audit.py "$scratch/batch" --regions "$scratch/regions"
```

Set `RSD` to the checkout at `3ac575a1b997d826173ef9e7c890a5a1a1a94f32`. Set `UNICORN_PYTHON` if the Python environment containing Unicorn and Pillow has a different executable. The generated directory goes in the last positional slot of [the RSD runner](../../e22/run.py) with `--cohort extra`. Only eligible images appear in `reference.csv` and `branches.csv`. The source and binary archives stay in scratch.

## Source and license notices

[The source table](sources.csv) pins the exact commits and codeload archive digests. The links below point to the corresponding notices. TACLeBench uses individual licenses. Its requested citation is [Falk et al., WCET 2016](https://doi.org/10.4230/OASIcs.WCET.2016.2). This project calls the original TACLeBench initializer, kernel and verifier from separate drivers, renaming the original entry point at compile time. The standalone libraries use freestanding shims and [custom drivers](drivers/). The PLB solver uses its first supplied puzzle and a captured output routine.

| Input | Upstream license or notice |
|---|---|
| [lift](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/app/lift/lift.c) | Martin Schoeberl and Benedikt Huber, GPL-3.0-or-later |
| [ammunition](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/sequential/ammunition/ammunition.c) | Vladimir Makarov, GPL 2 and LGPL 2 per TACLeBench |
| [g723_enc](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/sequential/g723_enc/license.txt) | Sun Microsystems unrestricted-use notice |
| [anagram](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/sequential/anagram/anagram.c) | Raymond Chen, distribution permitted with alterations clearly marked |
| [isqrt](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/kernel/isqrt/isqrt.c) | MiBench source, unrestricted per file header |
| [sudoku](https://github.com/attractivechaos/plb/blob/ca35a7dfb2a235fa00fce58f7d1d426d69c6123a/sudoku/sudoku_v1.c) | Attractive Chaos, MIT |
| [qoi](https://github.com/phoboslab/qoi/blob/ffb2d2cb74a1de60819b21b939f7209aa53e91c1/qoi.h) | Dominic Szablewski, MIT |
| [lz4](https://github.com/lz4/lz4/blob/dbf3c319f9f8afafc1ce69c56ba5f5040aef04d4/lib/lz4.c) | Yann Collet, BSD-2-Clause |
| [puff](https://github.com/madler/zlib/blob/3a4e51569cbdf19726935cd308e69d395d051935/contrib/puff/puff.h) | Mark Adler, zlib-style terms in puff.h |
| [jsmn](https://github.com/zserge/jsmn/blob/25647e692c7906b96ffd2b05ca54c097948e879c/jsmn.h) | Serge Zaitsev, MIT |
| [picohttp](https://github.com/h2o/picohttpparser/blob/dd573d8fa9264c646a400e96ce9f07dea6f156e4/picohttpparser.c) | Kazuho Oku et al., MIT or Perl license |
| [libcsv](https://github.com/rgamble/libcsv/blob/b1d5212831842ee5869d99bc208a21837e4037d5/libcsv.c) | Robert Gamble, LGPL-2.1-or-later |

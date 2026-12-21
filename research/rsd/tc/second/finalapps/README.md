# Eight post-refinement RV32 inputs

All eight [preselected candidates](SELECTION.md) passed on the first input size. These are supplementary tests chosen after the earlier 54 programs. None of their application sources or ROMs occurred in those two cohorts. The common runtime, driver boundaries and verification tools are reused. Two inputs share the LLVM test suite, and some domains recur across cohorts. The suite is purposive, with repeated deterministic work units. It does not represent eight independent application populations.

Only functional execution informed repetition counts. No predictor output or hardware timing entered selection or validation. During bring-up the TLSF fault target changed from a copy of the writer's byte to actual allocator block sizes, so flipping a bit tests the size and alignment contract. The same 512 requests and two repetitions were retained. [Attempts](attempts.csv) report the final fixtures. No candidate was replaced or excluded.

## Functional counts

| Program | Repeats | Instructions | Conditionals | Sites | Instructions in calls | Conditionals in calls |
|---|---:|---:|---:|---:|---:|---:|
| fannkuch | 1 | 666,186 | 118,803 | 28 | 99.75% | 99.70% |
| sieve | 3 | 505,741 | 141,346 | 19 | 94.86% | 94.01% |
| sqlend | 3 | 724,188 | 128,795 | 74 | 98.85% | 98.61% |
| fix16 | 3 | 552,354 | 83,303 | 35 | 78.61% | 66.50% |
| tlsf | 2 | 579,609 | 94,098 | 123 | 77.39% | 66.30% |
| fastlz | 2 | 715,824 | 137,923 | 43 | 82.64% | 70.11% |
| optparse | 5 | 574,670 | 109,392 | 68 | 65.30% | 59.35% |
| rectpack | 4 | 579,184 | 134,203 | 60 | 91.63% | 90.36% |
| **Total** | | **4,897,756** | **947,863** | **450** | **4,240,385** | **779,007** |

[The manifest](manifest.csv) counts complete images from reset through the terminal jump, including output verification. [The site table](sites.csv) keys each conditional by program and PC with instruction word, target, dynamic count and taken count. Of 947,863 branches, 519,271 were taken. [Call counts](audit.csv) use the [listed entry points](qa.py) through return to their callers, including their callees. Thus they include the SQLite compatibility helpers, the LLVM output adapters and the sort-order checks performed by the packer. The broader benchmark-body counters in attempts.csv also cover the fixture drivers.

## Sources and checks

[The inventory](sources.csv) pins the 19 individual source and notice records. Only the listed files are fetched. The LLVM root notice is recorded in both program directories. The original application code and build products stay in scratch. The following links identify the upstream material and its published notices.

| Source | Execution and verification |
|---|---|
| LLVM SingleSource [BenchmarkGame/fannkuch.c](https://github.com/llvm/llvm-test-suite/blob/95bd44e2419211961568c2df158db7c40f015595/SingleSource/Benchmarks/BenchmarkGame/fannkuch.c) and [Shootout/sieve.c](https://github.com/llvm/llvm-test-suite/blob/95bd44e2419211961568c2df158db7c40f015595/SingleSource/Benchmarks/Shootout/sieve.c) | [Fannkuch](fannkuch_driver.c) calls the original static routine with seven elements, three zeroed arrays and suppressed display. Python exhausts all 5,040 permutations independently. [Sieve](sieve_driver.c) calls the original main with argument 1 and captures the prime count for comparison with trial division. These two files credit their source collections. See the [LLVM project terms and third-party list](https://github.com/llvm/llvm-test-suite/blob/95bd44e2419211961568c2df158db7c40f015595/LICENSE.TXT). Neither directory has its own notice at this revision. |
| [SQLite complete.c](https://github.com/sqlite/sqlite/blob/16727f122fe262024aa445a186933a7b955b9e49/src/complete.c), [public domain](https://www.sqlite.org/copyright.html) | [The driver](sqlend_driver.c) calls the UTF-8 statement-completion routine on 256 ASCII fragments in twelve classes. Explicit completion bits are cross-checked with Python's host SQLite. This tests completion, including trigger termination, without executing statements. A [small header](sqliteInt.h) supplies types, ASCII predicates and case folding. |
| [libfixmath](https://github.com/PetteriAimonen/libfixmath/blob/eb9220c57e477e822357e28f86c909f381a5e751/LICENSE), MIT | [Multiply and divide](fix16_driver.c) 1,024 signed Q16.16 pairs. Compare every result against integer arithmetic rounded to nearest with halves away from zero. |
| [TLSF](https://github.com/mattconte/tlsf/blob/046e3031054492dde4d9ff4b2e2e4a2bc61afdc4/tlsf.h), BSD three-clause | [Exercise](tlsf_driver.c) allocations, frees and resizes across 24 slots in a 16 KiB pool. Check payload endpoints including preservation across growth, alignment, returned block capacities and the library's heap and pool consistency checks. This does not prove arbitrary allocation behavior. |
| [FastLZ](https://github.com/ariya/FastLZ/blob/b1342dabcf5257ab303743c9332fe75e9147a011/fastlz.c), MIT | [Round-trip](fastlz_driver.c) 8,192 bytes of records, runs and literal data through level 1. Use the upstream freestanding byte-copy path. Require a smaller compressed size, exact restored size and original bytes. The check allows multiple possible compressed representations. |
| [Optparse](https://github.com/skeeto/optparse/blob/a86877ed301d89a4eb64feb08f23af395aede2ed/optparse.h), public-domain dedication | [Parse](optparse_driver.c) 96 command lines mixing short groups, long names, attached and separate arguments, and reordered operands. Check the full serialized option and operand stream. |
| [stb_rect_pack](https://github.com/nothings/stb/blob/21866938dc8288aec83f31bb02e655a0d3847cd7/stb_rect_pack.h), MIT or public domain | [Pack](rectpack_driver.c) 160 rectangles into a 256 by 512 bin. Input already has the required order, checked using both upstream comparators via the [customizable sort hook](rectpack_impl.c). Compare placement against Python's minimum-height, leftmost placement over a dense array of column heights. |

The [fixture generator](vectors.py) uses exact deterministic inputs. A [small freestanding header](port.h) declares the hosted functions implemented by the drivers. No hosted libc or operating system is linked.

## Reproduction

From this folder, the first command checks the [archived digests](evidence.sha256), previous-cohort disjointness, fixture generation, fault records, site targets and totals using only standard Python with SQLite support.

```sh
python3 -B qa.py
scratch=$(mktemp -d)
python3 -B build.py "$RSD/Processor" "$scratch"
python3 -B qa.py "$scratch"
```

For the remaining steps set RSD to [the pinned checkout](https://github.com/rsd-devel/rsd/tree/3ac575a1b997d826173ef9e7c890a5a1a1a94f32). The tested tools were riscv64-elf GCC 16.2.0, Python 3.12.16, Unicorn 2.1.4 with C headers and shared library, a host C11 compiler and curl. Allow about 230 MiB scratch space. [The builder](build.py) uses the [newapps harness](../newapps/assemble.py), [unchanged link layout](../../unseen/prepare.py) and RV32IM with Zicsr and Zifencei, ILP32, strict alignment, -O2 and no LTO. Final images use 64 KiB ROM, a 96 KiB static RAM limit and a stack below the 128 KiB RAM boundary. The largest occupied ROM extent was 24,592 bytes including the reset gap. FastLZ had the deepest stack at 32,896 bytes and the largest static RAM footprint at 24,828 bytes.

Every accepted ELF returned 0x600d0001 before corruption and zero after an injected low-bit error in the named output immediately before verification. The [C reference](../inputs/reference.c) and [Unicorn cross-check](../inputs/crosscheck.c) agree at every retirement under the [startup CSR convention](../inputs/README.md), including 3,274,467 nonzero destination fields with eight supplied misa values. [Replay counts](unicorn.csv) cover all eight traces. The [full audit](../newapps/qa.py) reconstructs ROM from ELF, verifies PC continuity and branch targets, and checks RAM writes and reads. It observed 738,820 loads and 532,388 stores with zero unwritten RAM bytes read. A second build in a separate directory using the pinned source cache matched all [eight ELF digests](elf.csv), manifests, site counts and replay tables.

Pass `$scratch/batch` to [grid.py](../core/grid.py) with `--new-inputs`. Functional admission leaves the RTL timeout and hardware validation to the subsequent simulator run.

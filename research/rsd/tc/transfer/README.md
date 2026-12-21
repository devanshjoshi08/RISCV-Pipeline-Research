# Additional RV32 transfer programs

Eight of the nine [preselected workloads](SELECTION.md) passed clean and fault-injected runs in Unicorn and agreed with the independent RV32 interpreter. Together they execute **5,624,806 instructions and 989,316 conditional branches**. The [attempt log](attempts.csv) includes the rejected program. The harness collects no predictor results. Program sources differ from the earlier 37 RV32 workloads, although domains such as image processing, audio, sorting and containers recur.

| Program | Calls | Instructions | Conditionals | Kernel instruction share | Kernel conditional share |
|---|---:|---:|---:|---:|---:|
| bitcount | 29 | 358,272 | 34,512 | 50.33% | 51.76% |
| bitonic | 32 | 177,313 | 28,093 | 96.48% | 94.88% |
| cjpeg_transupp | 1 | 1,509,404 | 315,768 | 97.77% | 97.75% |
| h264_dec | 2 | 437,416 | 87,803 | 9.33% | 2.22% |
| adpcm_dec | 7 | 397,163 | 71,753 | 2.63% | 1.17% |
| gsm_dec | 1 | 1,146,004 | 212,186 | 93.04% | 89.90% |
| powerwindow | 1 | 1,155,636 | 140,597 | 84.96% | 68.93% |
| khash | 1 | 443,598 | 98,604 | 91.99% | 88.18% |
| **Total** | | **5,624,806** | **989,316** | **77.06%** | **73.85%** |

The [audit](audit.csv) counts 4,334,511 instructions and 730,595 conditionals in each program's designated `*_main` and its callees, pooled over all eight images. The remaining instructions include 350,098 before the repetition wrapper, 881,017 in initialization and driver work, and 59,180 after the wrapper. For H.264 the upstream initializer scans input arrays with a volatile mask. The SNU-RT G.722 initializer synthesizes data with a trigonometric routine while its decoder handles only two codes per call. Most instructions and branches in those two jobs are setup. Bitcount and bitonic repeat short fixed fixtures 29 and 32 times. These are whole-program checks with one input and layout per program. No instruction fraction is a cycle estimate.

## Validation

[The builder](build.py) uses the previous [RV32 compiler and startup path](../unseen/README.md), with GCC 16.2.0 at `-O2`, ILP32 and RV32IM with Zicsr and Zifencei. It obtains the uncached archive from each pinned GitHub commit using the codeload URL and verifies the digest in [sources.csv](sources.csv). It changes no upstream source files. Calls go through a separate freestanding driver, renaming upstream entry points at compile time. Bitonic and bitcount have initializers that fully reset their state. The other repeated fixtures also run the RSD data and BSS loader between calls. When one call is short the builder measures two calls, selects the minimum repeat count for 350,000 instructions or 32 calls, and checks the final instruction count. No inputs required downsizing.

- [Unicorn](reference.csv) checks the success marker 0x600d0001, inverts one bit of a named output before verification in a fresh run and requires rejection. The [branch reference](branches.csv) includes the instruction at the 0x1004 goal, excluding the terminal jump from its jump counts.
- The [independent interpreter](../unseen/rv32.c) reconstructs the same execution with RAM initialized to 0xa5. The [checker](../unseen/audit.py) verifies load segments, ROM, hex, register values, body boundaries, conditional counts and jump counts. All eight passed with zero reads of never-written RAM. The audit includes SHA-256 of the ordered decimal PC and direction pairs, separated by one space and terminated by LF. [Image metadata](manifest.csv) also records ELF, hex and generated fixture digests.
- GSM and powerwindow supplement their upstream checks with output comparisons against separate host builds of the same C implementation. The host uses 32-bit long arithmetic for the GSM source to match RV32. GSM compares all 3,200 PCM samples. Powerwindow compares all 26 final output bytes across the driver and three passenger windows. It does not validate intermediate control states. Host builds are cross-architecture checks of the same algorithms.
- The [khash driver](khash.c) counts 2,048 records indexed by `((271*i) ^ ((i*i)>>2)) % 421` for i from 0 through 2,047. It uses 769 preallocated buckets and 421 NUL-terminated keys, term0000 through term0420. Python constructs all expected frequencies, including absent keys. The program exercises the PLB dictionary implementation without file I/O or resizing.
- The other admitted jobs use their upstream acceptance tests. Those range from checksums to a few selected values. A successful low-bit fault check demonstrates sensitivity to that corruption only.

## Excluded case

The original BEEBS mergesort verifier rejected the clean RV32 result after 373,794 instructions. The [diagnostic](diagnose.py) regenerates the final mostly-equal input from the supplied generator, after accounting for four earlier 100-draw cases. A stable Python sort matches all 100 RV32 records. The [supplied arrays](mergesort.csv) differ at 17 values and 97 indexes. The original acceptance rule remains in force. Mergesort contributes no row to the simulator inputs. It was neither replaced nor rerun with a different verifier for admission.

## Reproduction

Run from this directory on a little-endian host using the same tools as the [previous transfer harness](../unseen/README.md). The processor tree is read only. Use a fresh batch path and optionally an archive cache. Supply the batch as the last positional path of [e22/run.py](../../e22/run.py) with `--cohort extra`. Its two reference tables select exactly the eight accepted images. The rejected image remains in scratch for diagnosis.

```sh
scratch=$(mktemp -d)
./reproduce.sh "$RSD/Processor" "$scratch/batch" "$scratch/archives"
```

## Source notices

These source URLs and [archive digests](sources.csv) identify the exact inputs. The [TACLeBench paper](https://doi.org/10.4230/OASIcs.WCET.2016.2) describes the collection. The bitcount file itself credits Bob Stout and Auke Reitsma and lists Snippets as its source. The MiBench label in the selection note describes the task family.

| Program | Upstream code or notice |
|---|---|
| bitcount | [Bob Stout and Auke Reitsma](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/kernel/bitcount/bitcount.c), free use, modification and redistribution |
| bitonic | [Chris Leger](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/kernel/bitonic/bitonic.c), MIT |
| cjpeg_transupp | [Thomas G. Lane, IJG notice](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/sequential/cjpeg_transupp/README). This software is based in part on the work of the Independent JPEG Group. |
| h264_dec | [ITU copyright and warranty notice](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/sequential/h264_dec/copyright.txt), MediaBench II |
| adpcm_dec | [Sung-Soo Lim, SNU-RT Benchmark Suite](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/sequential/adpcm_dec/adpcm_dec.c), free use, modification and redistribution with attribution |
| gsm_dec | [Jutta Degener and Carsten Bormann, TU Berlin](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/sequential/gsm_dec/COPYRIGHT), permission with notice retained |
| powerwindow | [CoSys-Lab, University of Antwerp](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/app/powerwindow/powerwindow.c), GNU GPL |
| khash | [Attractive Chaos](https://github.com/attractivechaos/plb/blob/ca35a7dfb2a235fa00fce58f7d1d426d69c6123a/ext/khash.h), MIT |
| mergesort | [Embecosm and the University of Bristol](https://github.com/mageec/beebs/blob/049ded9f3aeb5591f553879d3a0376b8614e9422/src/mergesort/libmergesort.c), GPL-3.0-or-later |

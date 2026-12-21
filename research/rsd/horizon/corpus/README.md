# Public trace feasibility

**Decision.** A million-instruction RISC-V validation fixture works with two small HTTP range reads. I found no comparably convenient public multi-application RISC-V collection with both the needed fields and measured out-of-order timing. Use the existing CBP windows to screen broader workload diversity, then validate timing-dependent hypotheses in executable RTL. The public examples below expose architectural execution order. They cannot establish actual overlap, dependencies on squashed paths, issue order, memory-order violations, recovery time or speedup.

## Verified RV64 input

[Olympia](https://github.com/riscv-software-src/riscv-perf-model) models an out-of-order RISC-V processor. Its [trace guide](https://github.com/riscv-software-src/riscv-perf-model/blob/6eb633dca8bb7d87a7aba4b7e629a0ad8e903584/traces/README.md) identifies [core_riscv.zstf](https://github.com/riscv-software-src/riscv-perf-model/blob/6eb633dca8bb7d87a7aba4b7e629a0ad8e903584/traces/core_riscv.zstf) as a CoreMark hot spot from Dromajo. The functional generator supplies RV64 instruction bits, taken targets and memory access records. The [repository license](https://github.com/riscv-software-src/riscv-perf-model/blob/6eb633dca8bb7d87a7aba4b7e629a0ad8e903584/LICENSE) is Apache 2.0. I did not verify a separate grant to redistribute the trace. See also [EEMBC's acceptable use agreement](https://github.com/eembc/coremark/blob/main/LICENSE.md) regarding the trademark. No trace is included here and no benchmark score is claimed.

Run from this directory with Python 3, zstd on PATH and HTTPS access. Leave Python assertions enabled.

```sh
python3 -B sample.py | diff -u sample.txt -
```

[Probe](sample.py) and [observed digests](sample.txt) use byte ranges 661497–662368 for the 36-entry index and 0–178606 for the first ten complete frames, totaling 179,479 of 662,369 bytes. It checks HTTP 206, frame lengths, instruction counts, all ten successor PCs from the index and every recorded taken conditional destination against its decoded displacement. Decode standard B and compressed BEQZ/BNEZ displacements for untaken targets too. Target-record presence supplies direction. No conditional targeted its own fall-through. The branch digest covers little-endian unsigned ordinal (one-based, 4 bytes), PC (8), decoded target (8) and taken (1). Unknown records abort. Use a full [STF reader](https://github.com/sparcians/stf_lib) for other trace versions.

The first 1,000,000 instructions have 172,256 conditionals, 86,680 taken, 151,515 memory reads and 40,549 writes. Only 138 distinct conditional PCs and 1,113 distinct memory start addresses occur. Use this to test compressed-instruction handling and byte-range overlap logic. Do not extrapolate workload coverage or assume physical addresses, valid memory values, full initial machine state or observed hardware dependencies.

## Available local screens

- [CBP 2025 full traces](https://zenodo.org/records/15883615). All six gzip files in each of `/tmp/rsd-cbptime.nDB1RNE5/windows` and `/tmp/rsd-cbptime-later.dLMpwvGK/windows` match input SHA-256 in [first](../../cbp-time/windows.csv) and [following](../../cbp-later/inputs.csv) manifests. Each is named by group. Twelve adjacent-paired windows of 2.4M records yield 28.8M architectural records across six source members. Read gzip with the [pinned library](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/trace_reader.h), retaining 64-bit PCs, explicit direction, taken next PC, memory address, size and registers. Untaken destination is absent. The [branch export](../../external/reader.md) discards memory and truncates PC.
- [Dimitrios Chasapis, SPEC CPU 2017 ChampSim traces](https://zenodo.org/records/10960004). Found 20, 18 and 57 xz prefixes under `/tmp/rsd-e18/spec`, `/tmp/rsd-e18/late` and `/tmp/rsd-tc.63vJe9Ee/regions/data`. [Existing selection](../../tc/regions/README.md) gives 95 × 3M positions across 20 x86 programs. Counts checked here, no new prefix validation. Keep native PCs, register IDs and data addresses. [Branch classification](../../champ/convert.py) is heuristic. Taken destination needs the next record and exact memory access widths are missing.
- Both Zenodo records specify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit creators, cite the records and license, and describe any changes.
- [Six local RV32 apps](../../tc/cross/apps/manifest.csv) already span 2.09–4.69M instructions per program, 19,099,946 total. These small embedded workloads support executable follow-up via [the local memory study](../memory/). I found no additional large native STF corpus in the project or associated scratch trees searched.

For new RISC-V workloads, follow Olympia's Linux Pegasus tracing recipe, pin binaries, inputs and region boundaries before scoring, and verify branch targets and access widths against an independent execution. That acquisition was not run here. A replay model would still need explicit latency and recovery assumptions.

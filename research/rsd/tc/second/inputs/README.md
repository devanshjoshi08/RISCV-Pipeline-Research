# Unchanged SoomRV images and retirement checks

All 45 existing 64 KiB RV32 ROMs are usable without recompilation or relocation. The [adapter](../core/adapter.py) changes SoomRV's entry point to 0x1000 and exposes the low 64 KiB to both instruction fetch and data reads. The original RAM at 0x80000000 through 0x8001ffff starts zeroed. The [manifest](manifest.csv) records the original hex digest, binary image digest and reference digests for each program. No benchmark binary or trace is redistributed here.

## The two-instruction difference

The [pinned CSR implementation](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/CSR.sv#L507) and [reset value of misa_X](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/CSR.sv#L692) give misa = 0x40941105. The F extension bit is clear. Startup writes mtvec, reads misa at 0x1020, masks F and takes the branch at 0x1028 to 0x1034. The original RSD reference continued through 0x102c and 0x1030. All 45 SoomRV references therefore retire two fewer instructions each. Their conditional counts, pre-goal jump counts and final 32 integer registers match the earlier references. Conditional directions can differ between the cores even at startup.

The [sequential checker](reference.c) adapts the [earlier interpreter](../../unseen/rv32.c) to emit every instruction, including the first self-jump at 0x1004. Instruction fetches are four-byte aligned. Unsupported instructions, invalid addresses and unexpected CSR accesses fail. No trap or interrupt is expected. The reset assumptions matter for libcsv, where 1,174 widened loads touch a padding byte before it is written. The [earlier audit](../../unseen/audit.py) identifies these loads. The reference uses zero for that byte to match the adapter.

Each headerless trace record consists of six little-endian unsigned 32-bit integers in order.

| Word | Meaning |
|---:|---|
| 0 | Instruction byte PC |
| 1 | Instruction bits |
| 2 | Architectural next byte PC |
| 3 | Written integer register, zero for no architectural write |
| 4 | Value written, zero when word 3 is zero |
| 5 | Bit 0 conditional, bit 1 taken, bit 2 JAL, bit 3 JALR, bit 4 reserved for traps |

Jumps always have bit 1 set. The manifest's JAL count excludes the final jump. The trace contains it. The last record is (0x1004, 0x6f, 0x1004, 0, 0, 6).

## Independent execution and observation

[Unicorn 2.1.4 replay](crosscheck.c) checked 22,630,716 PCs and instructions, 4,304,673 conditional outcomes and 15,506,584 nonzero destination fields. Unicorn reads misa as 0x4014112d. On entry to PC 0x1024, the checker verifies that result and substitutes the SoomRV value in x10. These 45 CSR results are supplied explicitly. The other 15,506,539 writes are checked against independent emulation. No instruction bytes change. The checker compares the next PC on every following callback, stops on the second observation of 0x1004 and checks all final register values. See the [per-program totals](unicorn.csv). The [site reconstruction](profile_sites.py) also checks that every executed conditional target differs from fall-through, so consecutive retired PCs distinguish its outcomes.

The [main monitor](../core/monitor.svh) follows [upstream predecode through rename and commit](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/sim/Top_tb.cpp#L343-L469). It reads the physical writeback value or a sign-extended rename immediate. The [additional checks](monitor_checks.svh) verify sequential retirement, rename tag, register, fetch ID, final halfword offset and ROB retirement validity. Replayed rename-map repairs are excluded. On each retiring conditional they compare the predecoded direction against the PC-file direction seen by the integer ALU, then compare that port's redirect request with the ROB outcome and predicted direction. They track the first terminal jump even if several lanes retire in the last cycle.

These are effective conditional-direction errors after [front-end correction](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/IFetchPipeline.sv#L308-L345). The [aligner](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/InstrAligner.sv#L156-L166) associates a taken prediction with the final halfword. Raw TAGE responses, redirects before predecode, unretired instructions and indirect-target problems require separate observations. A zero conditional target count still permits target repairs earlier in fetch. These checks do not establish memory ordering correctness or speculative path equivalence.

## Reproduction

Run here with Python 3.10 or newer and assertions enabled. The offline input check reconciles the saved manifests with each earlier architectural reference. The [simulation verifier](verify_sim.py) reads only the flat archived logs, the checked manifests and the [per-site reference](sites.csv). It checks startup switches, the additional monitor counters, architectural counts, per-site executions and taken counts, conditional direction and target totals, and exact agreement between the native and raw summaries at every site.

```sh
python3 -B verify.py
python3 -B verify_sim.py | cmp - movements.csv
python3 -B verify_sim.py --sites > "$OUT/per_site.csv"
```

For scratch logs pass `--scratch ROOT` with grid and anchors directories. Only `--partial` allows missing jobs. It includes complete five-arm programs and complete groups in the output. Empty files are skipped in that mode.

For full regeneration use a little-endian host, C11 compiler and the six original image directories, in the order below. The [builder](build.py) checks ELF loading and each original hex SHA-256, then writes the original .rom and .hex plus .trace and .regs. Keep about 550 MiB free in the batch directory. Supply the directory of the installed Unicorn 2.1.4 Python package containing lib and include, as provided by its macOS or Linux wheel.

```sh
python3 -B build.py "$BATCH" "$WORKLOADS" "$HOLDOUT" "$EXTENDED" "$UNSEEN" "$RECENT" "$TRANSFER"
U=$(python3 -B -c 'import pathlib,unicorn; print(pathlib.Path(unicorn.__file__).parent)')
python3 -B verify.py "$BATCH" --unicorn "$U"
python3 -B profile_sites.py "$BATCH" | cmp - sites.csv
```

The six source sets are [workloads](../../../workloads/README.md), [holdout](../../../holdout/README.md), [extended](../../../extended/README.md), [unseen](../../../unseen/README.md), [recent](../../unseen/README.md) and [transfer](../../transfer/README.md).

## Site evidence

The [movement table](movements.csv) reports cumulative conditional errors relative to raw. Sites are keyed by both binary and byte PC. A negative delta favors the candidate. Gross decreases and increases sum absolute error changes separately over improving and worsening sites. An omission removes that site's contribution from the sum with all other observations held fixed. These are descriptive counts on the same runs. They cannot predict the result of changing only one hardware entry.

| Cohort | Program-PCs | Raw errors | Long delta | Projection delta | Joint delta |
|---|---:|---:|---:|---:|---:|
| Earlier 26 | 1,836 | 40,932 | −1,598 | −116 | −1,399 |
| Recent 11 | 740 | 45,366 | +231 | −229 | +138 |
| Transfer 8 | 445 | 10,858 | −181 | −86 | −159 |
| All 45 | 3,021 | 97,156 | −1,548 | −431 | −1,420 |

Joint saved 4,371 errors at 317 sites and added 2,951 at 473. Two large decreases came from consecutive runs of taken conditionals with an exit. In cover, PC 5860 repeated 118 taken and one not taken 686 times. In duff, PC 6164 repeated 99 taken and one not taken 623 times. No other conditional retired inside either block. Those sites saved 685 and 622 errors respectively. Outside them, joint saved only 113 errors in total. In expint, a decrease of 334 at PC 6076 nearly cancels an increase of 328 at PC 6088. The examples were examined after observing the results.

| GSM location | Executions | Taken | Raw errors | Long | Projection | Joint |
|---|---:|---:|---:|---:|---:|---:|
| 8244 (0x2034) | 24,960 | 3,120 | 22 | 22 | 10 | 11 |
| 7348 (0x1cb4) | 3,200 | 3,120 | 125 | 8 | 123 | 11 |
| All 82 GSM sites | 212,186 | — | 775 | 570 | 746 | 563 |

PC 8244 is a forward branch whose own stream repeats seven not taken and one taken 3,120 times. Consecutive visits within each block occur six retired conditional events apart. This site accounts for 11 of the 212 fewer GSM errors under joint. The largest GSM contribution came from PC 7348, a backward branch with 80 blocks of 39 taken and one not taken, two retired conditional events apart within a block. Long saved 117 errors and joint saved 114 there. Across the other seven transfer programs combined, joint added 53 errors.

The [site table](sites.csv) counts visits preceded by 32 or 64 consecutive retired conditional outcomes with period 12, requiring a complete window. PC 8244 has 9,364 such windows at 32 and none at 64. PC 7348 has 2,000 and 720. These descriptors exclude jumps, padding and speculative events. They do not identify a live predictor state or explain a particular override.

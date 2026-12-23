# Register identity and comparisons on x86 committed traces

## Why check this

[ChampSim #30](https://github.com/ChampSim/ChampSim/issues/30) reported mixed-width dependencies in 2020. A [published Perlbench example](https://github.com/ChampSim/ChampSim/issues/30#issuecomment-623026132) already showed IPC changing from 1.011 to 0.98 with 500M/1B instructions and no prefetch. See also [PR 32](https://github.com/ChampSim/ChampSim/pull/32), [#575](https://github.com/ChampSim/ChampSim/issues/575) and [Feliu et al., IISWC 2023](https://webs.um.es/aros/papers/pdfs/jfeliu-iiswc23.pdf) for ARM trace conversion effects on predictor ranking. We test a narrower question. Can a trace itself falsify recorded producer relationships and do those relationships affect the *increment* assigned to predictors when predictions are held fixed?

## Reproduction

Run from the interactions directory. The local build inputs are in Makefile. All runs use one sequential worker. Source manifests and trace SHA-256 checks are in aliases/run.py. The .tmp files caching Intel references can be removed. intel.csv records the URL and SHA-256 per build.

```sh
python3 aliases/pinmap.py
make aliases/audit aliases/timing aliases/choices
python3 aliases/run.py audit audit.csv graph,spec26,server,gtrace,ai,spec17 1000000
python3 aliases/run.py audit pair.csv graph,spec26,server,gtrace,ai,spec17 1000000 1
python3 aliases/audit_score.py
python3 aliases/audit_score.py pair.csv
python3 aliases/run.py timing timing.csv graph,spec26,ai,spec17 1000000 150000
python3 aliases/timing_score.py
python3 aliases/run.py choices choices.csv graph,spec26,ai,spec17 1000000 150000
python3 aliases/choice_score.py
python3 aliases/held.py
python3 aliases/held_score.py
python3 aliases/ablate.py
python3 aliases/ablate_score.py
python3 aliases/gcc.py
python3 aliases/splits.py 644.nab_s-12459B
python3 aliases/splits.py 605.mcf_s-472B
python3 aliases/self.py 602.gcc_s-734B
```

## Encoding and uncertain provenance

pinmap.py reconstructs the enumerations directly from [Intel's Pin REG reference](https://software.intel.com/sites/landingpage/pintool/docs/98547/Pin/html/group__REG.html) for builds 98484, 98547, 98869, 99633 and 100099. Builds through 99633 in the sample agree on 68 GPR names and parent IDs. The byte masks follow [Intel SDM vol. 1 §3.4.1.1](https://www.intel.com/content/dam/develop/external/us/en/documents-tps/253665-sdm-vol-11.pdf#page=75). AL writes byte 0, AH byte 1, AX bytes 0–1 and EAX all bytes by zero extension. RSP, RFLAGS and RIP have IDs 6, 25 and 26. In the APX-era build 100099, RFLAGS and RIP become 41 and 42. Subregister IDs also differ. The table here applies to legacy builds only. Another lane checked actual distributed headers in ../../literature/pin_ids.csv.

[ChampSim's Pin tracer at 5f0be14](https://github.com/ChampSim/ChampSim/blob/5f0be14a12f81baec35583dd4721afa654e93981/tracer/pin/champsim_tracer.cpp#L221-L233) emits uncanonicalized register IDs and its [core](https://github.com/ChampSim/ChampSim/blob/5f0be14a12f81baec35583dd4721afa654e93981/src/ooo_cpu.cc#L435-L443) indexes raw IDs. This is a reference implementation. The exact producing build is unknown for V1. The same tracer uses UINT32 in WriteToSet, consistent with low addresses in GMS and AI, whereas SPEC17, Ligra and GAP have high addresses. The archives therefore require per-dataset checks. [LLBP](https://zenodo.org/records/13133243) includes ten gem5 traces and four conversions. They and GTrace lack eligible operand witnesses here and are excluded from timing. AI and GAP are exploratory only given sparse evidence.

The [V3 tracer](https://github.com/rahulbera/champsim-infra/blob/e00e89d2f697556977f44924be85f59c72e45ae0/tracer/pintool/pin/champsim_tracer_mt_roi_v3.cpp#L1578-L1600) calls REG_FullRegName for inputs and outputs. See its [documentation](https://github.com/rahulbera/champsim-infra/blob/e00e89d2f697556977f44924be85f59c72e45ae0/tracer/pintool/pin/README.md). The 14 SPEC26 V2 files have tracer 3 and features 3 throughout the first million records and no subregister IDs under the legacy table. The three timing treatments agree exactly. Width information already discarded by a tracer cannot be restored from parent IDs.

## Self-consistency

audit.cc compares repetitions within 128 macros with the same input IDs. Test A requires a single memory-read macro without stores or branches, with one GPR, or up to two in pair.csv. Test B requires a pure one- or two-GPR flags-only writer immediately followed by the same flags-only branch. Count EA or outcome changes across repetitions with no intervening recorded write to a raw source. Under deterministic operation, stable decoding, no hidden inputs and complete ordered execution, a missing writer must exist. Also count changes with an intervening write overlapping a mapped input. Fifteen width-specific XOR derangements of parent IDs are null controls. Correlated live writers can let incorrect maps explain some changes. Neither a specific changed byte nor a mapping is uniquely established by coverage alone.

| Sample | Prefixes | Changing EA without raw writer, up to two GPRs | Changing condition without raw writer |
|---|---:|---:|---:|
| SPEC17 | 95 | 99,821 / 11,645,867 | 66,760 / 3,159,654 |
| GMS | 8 | 407 | 52,678 |
| Ligra | 10 | 128,490 | 79 |
| GAP | 5 | 0 | 1 |
| AI | 15 | 0 | 0 |
| SPEC26 | 14 | 0 | 0 |

Legacy Pin IDs cover all observed changes above. SPEC17 gives 15,624 EA witnesses under the single-GPR filter. Average derangements cover 24,585 and 33,102 SPEC17 EA and condition changes in the expanded test. The GMS triangle prefix contributes 41,886 condition changes. Independently ../../literature/gms_inputs.py restricts comparisons to uninterrupted loop visits, finding 17,451 condition changes explained by exactly one EDX or EAX load writing the compared DX or AX.

## Fixed-event timing screen

profile.hh and timing.cc model dispatch and retirement width six, 320 macro ROB, dispatch+2 earliest issue, one-cycle register operations, exact start-address store edges within 320 macros, omitted RIP edges and approximate implicit RSP folding for branches and memory operations writing RSP. Demand-order caches have 32 KiB, 512 KiB and 4 MiB with 8/8/16 ways, 64-byte lines and latencies 4/12/36/120 cycles. A hit also waits for the latest load miss on the line. TAGE-SC-L is updated immediately on the correct-path stream and charges 12 cycles after error resolution. No ports, wrong-path activity, realistic store drain, physical timing, decoding or scoreboard validation. This is an analytical sensitivity model. A register-only backwards walk stops at each encountered load and truncates at 128 macros.

Raw tracks exact numeric IDs, byte tracks all overlapping writers, full treats every subwrite as overwriting the parent, and dword groups 32-bit names with 64-bit parents only. All cases include 150k warm and 850k measured macros. SPEC17 spans 20 programs with prefix means taken first. Across 207,915 errors, 32,629 change their load ancestry. Mean raw to byte cycles change +3.015% and median +0.659%. Five program means exceed 5% absolute change. xz +19.98%, nab +14.80%, lbm +12.25% and cam4 −9.78% illustrate sign variation. In 627.cam4_s-573B, 0x8c72d0 resets EDI before 0x8c72e7 updates RDI. Raw IDs leave the older chain live. GMS mean +13.62%, Ligra +5.96%, GAP +0.003%, AI −0.003% and SPEC26 zero.

GMS triangle has the same 34,615 errors under each map. Of these, 2,823 raw versus 32,794 byte have an ancestor load, and 30,048 change their feeder set. Measured cycles rise 857,928 to 1,430,326. For all L1 hits, 677,184 to 827,892. For perfect conditional branches, 489,793 to 491,346. Most of this effect needs both the load and the branch to matter.

## Controlled changes in estimated mechanism benefit

choices.cc compares fixed TAGE-SC-L labels with 2-bit bimodal (PC mod 16381) and 14-bit gshare (history XOR three adjacent PC fragments), counters initialized strongly not taken. Direction histories contain conditional outcomes for gshare. Oracle controls remove branch mistakes or force all loads to four cycles. Four optimistic memory controls offer +1 or +2 lines on per-PC line changes, repeated nonzero stride to the first different line within 16 steps, or the previous successor of a line for the same PC. Only the first outstanding offer per line is retained. A prior access cancels it and offers expire after 512 macros. On a matching demand miss, completion is at least demand issue+4 and trigger issue+3 plus original memory latency. There is no added traffic, pollution or bandwidth cost. choice_score.py checks identical error and offer counts across maps and rechecks all baseline/oracle cycles against timing.csv.

Examples below report 100 × (baseline cycles / changed cycles − 1). Ten illustrative cases selected after inspection were also run over [1M,1.85M) with the prior stream warming state. These later intervals are disjoint phases of the same workloads.

| Case and change | Raw first | Byte first | Raw later | Byte later |
|---|---:|---:|---:|---:|
| GMS triangle, next line | 11.96% | 31.07% | 12.85% | 30.37% |
| Ligra Triangle, stride | 25.58% | 51.81% | 32.83% | 57.97% |
| 602.gcc_s-734B, bimodal to TAGE | 8.54% | 1.73% | 8.74% | 1.74% |
| 657.xz_s-2302B, bimodal to gshare | −6.51% | 0.61% | 3.46% | 6.68% |
| 600.perlbench_s-210B, bimodal to gshare | −0.27% | 1.85% | 5.05% | 7.92% |

The two predictor ranking reversals do not persist. GCC retains a large change in benefit. Restoring RCX alone gives 2.00%, while restoring everything except RCX gives 7.85%. gcc.py verifies 10,476 and 10,486 repeated eight-PC sequences where the starting address decreases by eight without any raw R12 or RDX writer. The pattern is a self-update to RCX at 0x40f705, ECX to EDX at 0x40f708 and R12+RDX address at 0x40f70a. Treating that self-read as a constant contradicts the repeated EA change. For GMS, enabling only the RAX and RDX families restores a 66.43% cycle change and next-line speedup 31.17%.

Check held.py for 6- and 20-cycle recovery, disabling RSP folding, targeted zero-idiom and aggressive short self-read controls. Raw IDs lack opcode bytes. Two conspicuous differences between byte and full in mcf and nab disappear when short self-read ALU operations followed by compare and matching SETcc are treated as zero idioms. Evidence is insufficient to attribute those gaps to true partial writes. Full-parent canonicalization is therefore a strong practical control. An opcode-aware replay or fresh tracing is required for authoritative edge labels.

A broad follow-up reran the targeted zero-idiom sensitivity on all 118 Graph and SPEC17 prefixes. The largest remaining byte versus full difference across compared speedups was 0.036 percentage points (641.leela_s-334B gshare to TAGE). This narrow negative result depends on the heuristic. The default single-GPR audit was repeated after adding the two-GPR option and matched byte for byte.

```sh
python3 aliases/run.py choices choices_zero.csv graph,spec17 1000000 150000 1 2
python3 aliases/choice_score.py choices_zero.csv
```

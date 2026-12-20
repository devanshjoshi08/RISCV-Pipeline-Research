# R0 independent audit · 20 December 2026

**Follow-up.** The [E7 trace](E7.md) identifies which dynamic loads and stores were discarded during recovery.

**All 60 simulations reproduced the archived results.** The 48 history and training runs and 12 memory controls include repeated single-call controls. They cover nine distinct program images. The checker reconstructed all six CSVs from raw simulator logs, compared each against its new and archived version, and matched the 12 archived memory log excerpts. It also checked all 696 call windows against independently counted architectural instruction positions. See [recorded output](verified.txt) and [checker](verify_repro.py).

Run from this directory with Python and Unicorn 2.1.4, passing the completed directory printed by [the reproduction script](../preliminary/reproduce.sh).

```sh
python3 -B verify_repro.py /tmp/rsd-dec20/history-probe.EQM18QPy
```

The checker reads ROM images, hex inputs, register dumps, logs, configuration and CSVs. It performs no build. It shares the Unicorn reference engine with the original check but counts RV32 instructions from basic block sizes independently of the original per-instruction hook. It counts the terminal self-jump once. For each configuration it compares retired counts, 32 final integer registers, the exit address, call and fence positions, and emulated return values against the host checksums. The RTL provides final registers and an accumulated checksum for repeated calls. It does not export all per-call RTL return values, retired PCs or memory writes. These checks support equivalence on these outputs only.

The [E1 audit](E1.md) tests the timing of index 455 directly.

## Where the reversal occurs

All 12 memory configurations execute the same 24-call sorting binary, retire 5,246,265 instructions and match the reference registers. The six-bit setting takes 5,196,710 cycles against 5,100,604 for ten bits with adaptive memory prediction. That is 96,106 more cycles (+1.8842%), despite 2,879 fewer backend branch recoveries. Across all five fixed settings six bits uses fewer cycles.

| Adaptive sort interval | Six minus ten cycles |
|---|---:|
| Calls 1–7 | −13,618 |
| Calls 8–11 | +120,599 |
| Calls 12–24 | −10,882 |
| Startup, gaps and exit | +7 |

At six bits, pinning 455 alone adds 87,054 cycles to an empty fixed table. Adding it to the preset containing 512 and 452 adds 771,536. At ten bits the same contrasts are 100,172 and 762,142. This difference indicates a strong interaction with the other flags. The five presets cannot distinguish the interaction with 452 from the interaction with 512. The 24 calls share state and provide one deterministic run per configuration.

## What the timestamps mean

Source locations below refer to the patched RSD tree under `src/Processor/Src` at revision `3ac575a1b997d826173ef9e7c890a5a1a1a94f32`.

- `Verification/TestMain.sv:290–352,366–373` increments elapsed cycles before reporting retirements. The goal check uses the low 16 PC bits. `Scheduler/MemoryDependencyPredictor.sv:30–44,57–65,119–126` prints the zero-based counter at the write edge, one edge after the violation request. Add one to each raw MD_EVENT to put it on the elapsed-cycle axis. Reads on the write edge see the old value under `Primitives/RAM.sv:12–41,898–907`. A write time is distinct from the first affected dispatch.
- The 455 write occurs at elapsed 1,353,597 in call 8 at six bits and 2,191,209 in call 12 at ten bits. These are respectively 441 and 40,382 cycles after the corresponding call marker. Forcing at the call marker changes both within-call offsets. Treat that intervention as a test of early versus late activation.
- The logger reports at most 20 pending requests, even when writes are disabled. All 12 runs remain below the cap. The adaptive runs have three writes each versus one and two memory recoveries for six and ten bits. `Recovery/RecoveryManager.sv:246–253` counts selected recovery episodes. The branch counter includes target errors. Neither counter identifies the path of a training request.
- A set bit makes a dispatched load depend on the current vector of older, unissued stores in `Scheduler/WakeupLogic.sv:136–156`. An already empty vector adds no dependency. Direct cycle attribution requires observing blocked issue, other operand readiness and competing instructions.

## Which load trained the table?

The index is PC bits 11 through 2 in `Scheduler/SchedulerTypes.sv:424–440` and `Config/MicroArchConf.sv:79`. Across the full 64 KiB sorting ROM the only nonzero aligned words at indices 452, 455 and 512 are the loads at 0x1710, 0x171c and 0x1800 respectively. See [sort disassembly](../preliminary/evidence/sort.disasm). Other address spaces, stale queue metadata and speculative execution are outside this static check. The reference executes these loads 512,880, 484,440 and 24 times respectively.

**Index 512 is a strong candidate for speculative exit-path training.** The only architectural 0x1800 in the first call is instruction 219,810, five instructions before the fence. The first writes to 512 precede that fence by 181,486 cycles at six bits and 18,799 cycles at ten bits. With 64 active-list slots and the observed longest no-commit streaks of 36 and 33, a correct-path instance already in flight could have at most roughly (64 + 5 + 1) × (streak + 1) cycles left to the fence, or 2,590 and 2,380 cycles. This inference assumes accurate PC metadata, precise in-order retirement and the observed one micro-op per instruction. It does not establish how 455 trained.

The next trace should log full store and conflicting load PCs, addresses, unique dynamic IDs, and recovery causes. `LoadStoreUnit/LoadQueue.sv:178–243` can choose a queued load or a simultaneous load, with the latter able to overwrite the chosen PC. `Pipeline/MemoryBackEnd/MemoryTagAccessStage.sv:519–532,597–609` filters current flushes but training survives subsequent squashes. Distinguish a load discarded by its own memory-order recovery from one on an incorrect branch path. Follow both instructions and the older branch through recovery, including reused active-list slots. Then separate paired timing interventions on 455 from the effects of 452 and 512.

This independent audit was performed by a Codex subagent. The interpretation still requires human review.

# Rocket Chip SGF feasibility audit

Audit date: **2026-09-19** (America/Chicago)  
Upstream: `chipsalliance/rocket-chip`, `master`  
Pinned HEAD: **`ece7b9ad544b07df39cd13b6fd7236562a26355d`**, committed **2026-09-13 01:04:13 UTC**  
Read-only checkout: `/tmp/sgf-external-rocket` (shallow clone; no RTL modifications)

Pinned commit: <https://github.com/chipsalliance/rocket-chip/commit/ece7b9ad544b07df39cd13b6fd7236562a26355d>

## Recommendation

**Rocket is mechanically feasible and unusually reproducible, but it is a poor target for a claim that SGF is a new capability.** Native Rocket already has a speculative global history register, captures prediction-time history in every `BHTResp`, trains the pattern table with that checkpoint, and repairs history on a misprediction by restoring the checkpoint and inserting the actual direction. That is already the important mechanism usually meant by speculative global-history checkpoint/recovery.

Rocket is still a strong target if the research question is explicitly an **ablation or semantic comparison**:

- A: native Rocket checkpoint repair;
- B: a deliberately non-speculative resolved-history baseline;
- C: an explicit speculative/committed-register SGF formulation.

The likely result is that A and C are equal or extremely close on conditional-direction behavior. Any difference must be attributed to the exact update trigger or recovery rule, not to “speculation versus no speculation.” This makes Rocket less novel than CVA6 as an SGF transplant, but more practical and better maintained than a stale core such as biRISC. If implementation certainty and a valid controlled ablation matter most, Rocket is a reasonable choice. If demonstrating a new predictor facility matters most, it is the wrong choice.

## 1. Pipeline organization

Rocket is a scalar, single-issue, in-order core. The core RTL has explicit decode, execute, memory, and writeback state: `ex_*`, `mem_*`, and `wb_*` registers are declared in [`RocketCore.scala` lines 248-310](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L248-L310); decode begins at [lines 316-327](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L316-L327), execute logic is visible at [lines 511-609](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L511-L609), and memory-stage control-flow resolution is at [lines 620-636](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L620-L636). Together with instruction fetch, this is the conventional five-stage IF/ID/EX/MEM/WB organization.

The frontend itself is pipelined (`s0`, `s1`, `s2`). It registers `s1_pc`, `s2_pc`, and the `s2_btb_resp` at [`Frontend.scala` lines 107-123](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/Frontend.scala#L107-L123). The default core fetches 4 bytes per cycle and, with compressed instructions enabled, has fetch width 2 but decode/retire width 1: [`RocketCore.scala` lines 16-70](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L16-L70) and [`ICache.scala` lines 46-61](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/ICache.scala#L46-L61).

## 2. Predictor algorithm: exact behavior, and why it is not ordinary gshare

The default big Rocket tile enables a BTB because `RocketTileParams.btb` defaults to `Some(BTBParams())`: [`RocketTile.scala` lines 36-47](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/tile/RocketTile.scala#L36-L47). `DefaultConfig` instantiates a big core: [`system/Configs.scala` lines 14-28](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/system/Configs.scala#L14-L28). Small, medium, and tiny configurations explicitly disable the BTB, so they are unsuitable for this experiment without reconfiguration: [`rocket/Configs.scala` lines 99-174](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/Configs.scala#L99-L174).

Default predictor parameters are:

- 28-entry BTB, 6-entry RAS;
- 512-entry BHT/PHT;
- **1-bit** counter by default (`counterLength = 1`), despite the stale nearby comment saying “2-bit counters”;
- 8-bit global history, compressed to 3 history-index bits.

Evidence: [`BTB.scala` lines 13-25](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/BTB.scala#L13-L25) and the counter update cases at [lines 94-102](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/BTB.scala#L94-L102). With the default one-bit counter, a training write simply stores the actual outcome. The two-bit expression is used only if a configuration selects `counterLength = 2`.

The index is not classical full-width gshare. Exact default computation from [`BTB.scala` lines 76-87](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/BTB.scala#L76-L87):

1. Remove fetch-packet alignment bits: `hi = addr >> log2Ceil(fetchBytes)`.
2. Form a 9-bit address hash for 512 entries: `hi(8,0) XOR (hi >> 9)(1,0)` (the 2-bit second term is width-extended).
3. Compress the 8-bit GHR to 3 bits with a multiplicative hash. The constant is `floor((sqrt(3)/2) * 2^8)`; the high three product bits are selected.
4. Place those three history bits in index bits 8:6 and XOR them with the address hash.

Thus it is a hashed global-history predictor with partial-position XOR, not conventional `PC_index XOR full_GHR`. Calling it “gshare” without qualification is inaccurate.

The BTB lookup is done using `s1_pc`, and its response is captured for `s2`: [`Frontend.scala` lines 197-216](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/Frontend.scala#L197-L216). The frontend also predecodes the returned fetch packet. For a conditional branch it uses `bht.taken` (or the static force-taken control) and can calculate the direct target even when the BTB missed: [`Frontend.scala` lines 232-301](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/Frontend.scala#L232-L301). Because the default counter is one bit, `strongly_taken` is equivalent to `taken` in the default configuration.

## 3. Global history register and native checkpointing

The native BHT contains one 8-bit speculative `history` register initialized to zero: [`BTB.scala` lines 104-115](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/BTB.scala#L104-L115). There is **no separate committed GHR**.

However, every prediction response contains the full prediction-time history in `BHTResp.history`: [`BTB.scala` lines 59-64](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/BTB.scala#L59-L64). `BHT.get` uses the current GHR to index the table and copies that GHR into the response at [lines 88-92](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/BTB.scala#L88-L92). That response follows the instruction through the frontend and IBuf into `ex_reg_btb_resp` and `mem_reg_btb_resp`: [`RocketCore.scala` lines 255-273](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L255-L273), [lines 591-597](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L591-L597), and [lines 647-654](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L647-L654).

This is already a per-branch checkpoint. It is not a checkpoint stack or explicit committed copy, but an in-order scalar core does not need a stack to recover the oldest resolving branch: the resolving instruction carries the exact pre-branch snapshot, and all younger speculative contributions can be discarded at once.

## 4. Prediction files and data path

Primary prediction files:

- `src/main/scala/rocket/BTB.scala`: predictor parameters, `BHTResp`, BHT hash/table/history, BTB, RAS, speculative advance, training, and recovery.
- `src/main/scala/rocket/Frontend.scala`: `s0/s1/s2` frontend pipeline, predictor lookup, fetch-packet predecode, direction consumption, target generation, and `bht_advance` generation.
- `src/main/scala/rocket/IBuf.scala`: carries `FrontendResp.btb` into decode; `btb_resp` is exposed at [`IBuf.scala` lines 21-27](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/IBuf.scala#L21-L27) and selected at [lines 81-100](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/IBuf.scala#L81-L100).
- `src/main/scala/tile/RocketTile.scala`, `src/main/scala/rocket/Configs.scala`, and `src/main/scala/system/Configs.scala`: enablement and configuration selection.

## 5. Resolution files and exact resolution point

Conditional direction is computed in execute and registered as `mem_br_taken`; control-flow correctness is checked in the memory stage. The memory-stage next PC, wrong-NPC test, direction-misprediction test, and redirect are at [`RocketCore.scala` lines 620-636](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L620-L636). The BHT update is emitted from the memory-stage instruction at [lines 1114-1119](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L1114-L1119).

Primary resolution/recovery files:

- `src/main/scala/rocket/RocketCore.scala`: actual outcome, wrong NPC, redirect, flush, and BHT/BTB update messages.
- `src/main/scala/rocket/BTB.scala`: table training and speculative-history repair.
- `src/main/scala/rocket/Frontend.scala`: consumes redirect and resets/redirects frontend state.
- `src/main/scala/rocket/IBuf.scala`: kills buffered wrong-path instructions.

## 6. Approximate prediction-to-resolution latency (not misprediction penalty)

In an unstalled path:

- the BHT is looked up against the frontend `s1_pc`;
- its response is registered/consumed with the fetch packet in frontend `s2`;
- the instruction passes through decode, execute, then resolves during memory.

Therefore the approximate interval is **about 3 clocks from the s1 lookup to MEM resolution**, or **about 2 clocks from the s2 fetch/predecode direction decision to MEM resolution**. This estimate follows the actual registers and stage boundaries; it is not a claim about redirect penalty. Queue occupancy, I-cache/TLB latency, IBuf buffering, hazards, or replay can lengthen the wall-clock interval. The redirect penalty also depends on frontend refill and is a separate measurement.

## 7. Existing recovery path

On a memory-stage wrong NPC, `take_pc_mem` is asserted: [`RocketCore.scala` lines 627-636](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L627-L636). That signal:

- drives the corrected `mem_npc` back to the frontend through `io.imem.req`: [`RocketCore.scala` lines 1078-1083](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L1078-L1083);
- kills the instruction buffer: [`RocketCore.scala` lines 316-322](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L316-L322);
- kills/invalidates younger decode/execute flow through `take_pc_mem_wb` and `ctrl_kill*` logic: [lines 609-640](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L609-L640);
- resets the frontend fetch queue because `fq` is under `withReset(reset || io.cpu.req.valid)`: [`Frontend.scala` line 91](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/Frontend.scala#L91).

Predictor history is repaired in the same event. On a conditional-branch misprediction, native Rocket sets `history = Cat(actual_taken, prediction_history >> 1)`. On a non-branch wrong-NPC event, it restores `prediction_history` without inserting a conditional outcome: [`BTB.scala` lines 301-319](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/BTB.scala#L301-L319).

## 8. Exact history and table update conditions

The actual behavior is more capable than the stale comments at the top of `BHT` imply.

### Speculative advance

The frontend scans fetched instructions. For the first eligible conditional branch in the packet, it asserts:

`bht_advance.valid := fq.io.enq.fire && !wrong_path`

and supplies that fetch packet's `s2_btb_resp_bits`; see [`Frontend.scala` lines 270-297](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/Frontend.scala#L270-L297). The BHT then shifts the predicted direction from `bht.taken` into the live GHR: [`BTB.scala` lines 301-307](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/BTB.scala#L301-L307).

This advance is tied to a successfully enqueued, predecoded conditional branch and `!wrong_path`; it is **not restricted to a valid BTB hit** in the current implementation. `s2_btb_resp_bits` is captured even when `s2_btb_resp_valid` is false, and frontend predecode can use the BHT to predict a direct conditional branch on a BTB miss. This distinction matters because the proposed C behavior says “shift on conditional BTB predictions.” If that means only BTB hits, C is semantically weaker than native A.

### Resolution/training

`RocketCore` sends `bht_update.valid` for every valid memory-stage instruction not superseded by a WB redirect, and marks whether it is a conditional branch: [`RocketCore.scala` lines 1114-1119](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L1114-L1119). Inside the BHT:

- if `branch`, train the PHT at the fetch-packet PC using **the prediction-time checkpoint `d.history`** and actual `taken`;
- if that branch also mispredicted, replace live speculative history with checkpoint plus actual outcome;
- if it was not a conditional branch but nevertheless caused a wrong-NPC event, restore live history to the carried checkpoint;
- on a correctly predicted conditional branch, do not shift again at resolution, because its predicted outcome was already shifted speculatively and equals the actual outcome.

Exact logic: [`BTB.scala` lines 94-112](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/BTB.scala#L94-L112) and [lines 301-319](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/BTB.scala#L301-L319).

There is no confidence filter.

## 9. What SGF checkpoint state is actually needed

For native-compatible SGF, **no new checkpoint RAM or stack is needed**. `BHTResp.history` is already the prediction-time checkpoint and is already carried through the relevant pipeline stages. The proposed C design only needs:

- a committed-history register (8 bits at default parameters);
- an unconditional resolved-conditional-branch update of that committed register;
- an explicit choice of recovery source on mispredict;
- mode/config controls to select A/B/C without changing other predictor geometry.

For a conditional misprediction in this single-issue in-order machine, native repair

`checkpoint_before_branch shifted with actual`

and C repair

`committed_history_before_resolving_branch shifted with actual`

are normally equivalent: older branches have already resolved in order, correctly predicted older outcomes match their speculative bits, and younger speculative contributions are discarded. A separate committed GHR is thus redundant for the common conditional-direction case. Differences can arise from update-trigger mismatches, target/non-branch redirects, exceptional/replay timing, or a definition that includes fewer predicted branches than native predecode.

Priority must remain explicit when a resolution and a younger speculative advance arrive in the same cycle. Native source order gives misprediction recovery the final write over the earlier `bht_advance` write. C must preserve that recovery-wins behavior.

## 10. Exact files likely to change

Minimal research implementation:

1. **`src/main/scala/rocket/BTB.scala`** — required. Add mode parameters, committed GHR for C, non-spec history behavior for B, recovery selection, and any assertions/counters local to the predictor. Existing `BHTResp.history` should be retained as the training checkpoint.
2. **`src/main/scala/rocket/Configs.scala`** — likely required. Add clean `Config` fragments for Native A, NonSpec B, and SGF C while keeping table size, counter width, history length, BTB, RAS, and core constant.
3. **`src/main/scala/system/Configs.scala`** — likely required if named top-level emulator configs are desired for reproducible commands.
4. **`src/main/scala/rocket/Frontend.scala`** — only required if C intentionally changes the speculative-update trigger (for example, truly restricts updates to valid BTB hits) or if extra instrumentation is needed. Native already emits the needed `bht_advance` and checkpoint.
5. **`src/main/scala/rocket/RocketCore.scala`** — not required for basic C semantics because the existing update already carries branch/taken/mispredict/prediction checkpoint. It may be changed for performance counters or trace instrumentation.
6. **`.github/workflows/mill-ci.yml` / `build.sc`** — not required for RTL function; optional for automated A/B/C regression targets.

`IBuf.scala` and pipeline bundles should not need changes because `BHTResp.history` already propagates end to end.

## 11. Reproducible simulation and benchmark commands

### Official current build environment

The current source uses Mill, Nix, Verilator, CMake, and Ninja. The pinned flake declares Git, Make/autotools, Mill, device-tree compiler, Verilator, CMake, Ninja, Python, RISC-V GCC/GDB, OpenOCD, CIRCT, Spike, and `riscvTests`: [`flake.nix` lines 17-47](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/flake.nix#L17-L47). Submodules are also required (`hardfloat`, CDE, Chisel, diplomacy): [`.gitmodules` lines 1-12](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/.gitmodules#L1-L12).

The repository README's old quick-start `make verilog` text is partly stale. The authoritative current CI uses Nix + Mill. Reproducible setup and emulator build at the pinned commit:

```bash
git clone https://github.com/chipsalliance/rocket-chip.git
cd rocket-chip
git checkout ece7b9ad544b07df39cd13b6fd7236562a26355d
git submodule update --init --recursive

nix --experimental-features 'nix-command flakes' develop -c \
  mill -i 'emulator[freechips.rocketchip.system.TestHarness,freechips.rocketchip.system.DefaultConfig].elf'
```

This emulator target is defined in [`build.sc` lines 328-377](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/build.sc#L328-L377). The CI compile command is documented in [`.github/workflows/mill-ci.yml` lines 46-67](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/.github/workflows/mill-ci.yml#L46-L67).

Run the official ISA regression set for `DefaultConfig` exactly as current CI does:

```bash
nix --experimental-features 'nix-command flakes' develop -c \
  mill -i -j 0 \
  'runnable-riscv-test[freechips.rocketchip.system.TestHarness,freechips.rocketchip.system.DefaultConfig,_,_].run'
```

Source: [`.github/workflows/mill-ci.yml` lines 22-44](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/.github/workflows/mill-ci.yml#L22-L44). `build.sc` discovers binaries under `$RISCV_TESTS_ROOT/riscv64-unknown-elf/share/riscv-tests` and executes each with the generated emulator: [`build.sc` lines 520-580](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/build.sc#L520-L580).

For benchmarks, current source contains the riscv-tests benchmark list (`median`, `multiply`, `qsort`, `rsort`, `pmp`, `towers`, `vvadd`, `dhrystone`, `mt-matmul`) at [`RocketTestSuite.scala` lines 194-201](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/system/RocketTestSuite.scala#L194-L201), but the current Mill CI does not expose that legacy list as a one-command benchmark suite. Ask Mill for the artifact of the **exact named config**, then run that binary; do not use an unqualified `find ... | head`, which can silently select the wrong A/B/C build:

```bash
nix develop -c bash -lc '
  mill -i "emulator[freechips.rocketchip.system.TestHarness,freechips.rocketchip.system.RocketAConfig].elf"
  mill show "emulator[freechips.rocketchip.system.TestHarness,freechips.rocketchip.system.RocketAConfig].elf"
  # Use the exact PathRef printed by `mill show` as EMU, then:
  "$EMU" +cycle-count \
    "$RISCV_TESTS_ROOT/riscv64-unknown-elf/share/riscv-tests/benchmarks/dhrystone.riscv"
'
```

`RocketAConfig` is a planned name, not an upstream class; define separate A/B/C top-level configs before running this command and repeat with the exact corresponding artifact path. The emulator officially supports a bare-metal binary, `+cycle-count`, fixed `--seed`, and `--max-cycles`: [`emulator.cc` lines 56-102](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/resources/csrc/emulator.cc#L56-L102). For fair comparison, use identical binaries, fixed seeds, identical reset/table initialization, and report both cycles and branch-misprediction counts. Cycle count alone cannot explain predictor quality.

### Was it actually tested in this audit?

No local build or benchmark was executed. The audit host had Verilator but lacked both `nix` and `mill`, and the checkout was intentionally kept shallow/read-only. This is an environment limitation, not a claim that the commands were validated locally.

Upstream did test the pinned commit. GitHub Actions run **#1174** for this exact SHA completed successfully on 2026-09-13: <https://github.com/chipsalliance/rocket-chip/actions/runs/34729596612>. The workflow includes a matrix of compiled emulators and RISC-V ISA-test runs; its definitions are pinned above. This demonstrates current maintenance and baseline build health, but it does **not** test the proposed A/B/C changes or the benchmark command.

## 12. Difficulty estimate

**RTL difficulty: low to moderate.** The crucial checkpoint metadata and repair plumbing already exist. A minimal explicit committed-GHR C variant is concentrated in `BTB.scala`; config variants are straightforward Chisel/Scala parameter work.

**Verification difficulty: moderate.** Correct simultaneous update priority, non-branch target redirects, replay/exception cases, and the precise definition of “conditional BTB prediction” need directed tests or assertions. A/B/C must share exact predictor geometry and table initialization.

**Tool/setup difficulty: moderate to high for a new contributor.** Nix substantially improves reproducibility, but the Scala/Chisel/Mill toolchain, generator configuration, submodules, and long Verilator builds are heavier than a plain-SystemVerilog core. The pinned CI took roughly 21 minutes as a full matrix run; local single-config timing will vary.

**Research difficulty/novelty risk: high.** Native A already embodies speculative history plus checkpoint recovery. A null A-versus-C result is plausible and scientifically valid only if the study is framed as an ablation or equivalence test.

## 13. Poor-fit reasons and fair A/B/C design

### Why Rocket is a poor SGF novelty target

1. **SGF is substantially native already.** Speculative shift, prediction-time checkpoint, checkpoint-indexed PHT training, and mispredict repair are all present.
2. **Explicit committed history adds little in an in-order core.** The carried pre-branch snapshot is sufficient to discard all younger speculation.
3. **A and C can be functionally equivalent.** If C advances on the same branches and uses the same checkpoint for training, the only visible difference may be internal state representation.
4. **The proposed C trigger may accidentally be worse.** Native history advances for successfully enqueued predecoded conditional branches, including BTB misses. Restricting C to valid conditional BTB hits changes coverage and confounds the experiment.
5. **Default predictor is small and one-bit.** Aliasing and counter hysteresis may dominate small semantic differences. Results may not generalize to a conventional two-bit gshare.
6. **Generator complexity raises experimental friction.** The implementation delta is small, but Chisel/Mill/Nix and config composition are heavier than plain RTL.

### Semantically fair variants

| Variant | Fetch-time index/history | Speculative shift | Training index | Resolution update/recovery |
|---|---|---|---|---|
| **A: original Rocket** | Native live speculative GHR; hashed 8-to-3 history | On enqueued, predecoded conditional branch; predicted outcome | Carried prediction-time `BHTResp.history` | Correct branch: no history write. Mispredicted branch: checkpoint shifted with actual. Non-branch wrong-NPC: restore checkpoint. |
| **B: non-spec GHR (primary clean ablation)** | One resolved/committed GHR | None | Carried prediction-time history checkpoint, which is the history that selected the prediction | On every resolved conditional branch, train the prediction's indexed entry, then shift actual outcome. Redirects do not need to undo younger history because none was inserted. |
| **C: current SGF proposal** | Speculative GHR for prediction; committed GHR maintained separately | On conditional predictions, with no confidence filter | Carried prediction-time speculative-history checkpoint | On every resolved conditional, shift committed actual; on mispredict set speculative history to pre-branch committed history shifted with actual. |

For the cleanest comparison, C should use the **same branch-recognition/advance event as A**. If the intended C definition truly requires only conditional BTB hits, add a fourth label or state clearly that C changes both speculation policy and recovery representation. Otherwise A-versus-C is not controlled.

The primary B above preserves prediction-time indexing so A/B differ only in history freshness. This is intentionally different from the repository's existing canonical baseline, which indexes training with the live resolution-time GHR. If reproducing that exact baseline is required, label it **B_legacy** and define its training history as the live GHR before inserting the resolving branch's actual outcome. Training with the post-shift GHR assigns the counter to another context. Also keep counter-update semantics uniform: Rocket's two-bit mode computes the replacement value from the prediction-time `BHTResp.value`, whereas the local SGF predictor increments/decrements the live counter at resolution. A/B/C must all choose one policy; copying a prediction-time counter value from a different history index is invalid.

Hold constant across all variants: `DefaultConfig`/big core, BTB/RAS, 512 table entries, one-bit counter (or deliberately change all three to two-bit), 8-bit history and 3-bit history hash, hash function, binaries, compiler flags, simulator seed, reset warm-up, and measurement interval. Add counters for conditional predictions, speculative advances, resolved conditional branches, direction mispredicts, BTB misses, and recovery events. Report warm and cold behavior separately if table reset dominates short tests.

## Maintenance/source notes

The repository is active as of the audit date: the pinned master commit is six days old, the README advertises biweekly development meetings at [`README.md` lines 7-14](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/README.md#L7-L14), and exact-HEAD CI passed. The official Berkeley technical report page confirms Rocket is the in-order core generator, but the report is archived and should not override current RTL behavior: <https://www2.eecs.berkeley.edu/Pubs/TechRpts/2016/EECS-2016-17.html>. For this audit, pinned source and pinned CI are authoritative where old prose disagrees with implementation.

# External-core SGF integration plan: Rocket Chip

## Decision and scope

Use **Rocket Chip as the first external core for a controlled mechanism validation**, pinned to upstream commit `ece7b9ad544b07df39cd13b6fd7236562a26355d` (2026-09-13). This recommendation is about implementation practicality, maintenance, and experimental control. It is not a prediction that SGF will improve Rocket, and it does not support a novelty claim: native Rocket already speculates global history, forwards prediction-time history with the instruction, trains with that checkpoint, and repairs history on a misprediction.

The study should therefore be described as an **ablation and recovery-semantics comparison**. The initial result may be equivalence between native A and explicit dual-GHR C. That would be useful evidence, provided the experiment does not silently alter the hash, counter scheme, update event, or branch population.

No RTL is changed by this plan. No Rocket emulator or benchmark was run during research because the audit host lacks Nix and Mill. Upstream CI passed at the pinned commit, but that validates only upstream: <https://github.com/chipsalliance/rocket-chip/actions/runs/34729596612>.

The detailed source audit is in [rocket.md](/Users/satya_anandh/Developer/RISCV-Pipeline-Research/results_new/external_core_research/rocket.md).


**Fidelity boundary:** the host-native A/B/C_host profile below is an optional control experiment, not validation of the current SGF RTL. It retains Rocket’s event population, hash and counter-update rule. The user’s no-redesign constraint means that its accepted-prediction gating, conditional-only history and native recovery rules must not silently replace the frozen SGF behavior. Throughout that host-control discussion, “C” means **C_host**, not the required frozen-SGF C. The required current-SGF profile and its unresolved adapter obligations are specified at the end. No implementation is authorized by this document.

Rocket is recommended as an integration substrate and a strong native control, not as a proven drop-in match. None of the three audited cores is an exact match for the current custom predictor interface. An external-current-SGF result requires the frozen profile; a C_host result alone does not satisfy that goal.

## Host-native control profile — not frozen-SGF validation

Use a big Rocket core derived from `freechips.rocketchip.system.DefaultConfig`; small/medium/tiny Rocket configurations disable the BTB. Freeze these predictor parameters for all primary A/B/C builds:

```scala
BHTParams(
  nEntries     = 512,
  counterLength = 2,
  historyLength = 8,
  historyBits   = 3
)
```

Use no confidence filtering (`CONF_FILTER=0` conceptually; Rocket has no corresponding filter switch). Keep the native 28-entry BTB, 6-entry RAS, fetch width, caches, ISA options, hash, reset process, and all non-predictor configuration identical. Two-bit counters are a supported native Rocket parameter, visible in the update cases in [`BTB.scala` lines 94-102](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/BTB.scala#L94-L102), but they are **not the upstream default**; upstream defaults to one bit at [`BTB.scala` lines 13-17](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/BTB.scala#L13-L17). The two-bit profile is recommended because the current local SGF predictor uses two-bit counters and because it reduces one-bit volatility. Results must call it “native Rocket configured with its supported two-bit BHT,” not “the stock default.” A strict-default replication can be a separate uniformly one-bit sensitivity experiment.

Do not replace Rocket's index with the local core's simple XOR. All variants retain Rocket's exact address hash and 8-to-3 multiplicative history hash from [`BTB.scala` lines 76-87](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/BTB.scala#L76-L87). PHT capacity and history length also remain unchanged. This makes the independent variable the availability/recovery of speculative history.

One more counter choice must be frozen before coding. Native Rocket's two-bit update derives the replacement counter from the prediction-time `BHTResp.value`; the current local SGF increments or decrements the live PHT counter at resolution. These differ if the same entry is trained between prediction and resolution. Use one policy in all A/B/C variants. The least invasive primary experiment retains **native prediction-time counter-value semantics**. The required frozen-SGF profile instead uses live-counter training in both B and C; it is separate from this native control. Never use a counter snapshot that came from a different history index.

## Host-native control variants

| Variant | Prediction history | Speculative update | Training history | Resolution/recovery |
|---|---|---|---|---|
| **A — native** | Native live `history` | Native frontend advance | Existing `BHTResp.history` checkpoint | Existing checkpoint repair |
| **B — resolved-only clean ablation** | One GHR updated only by resolved conditional branches | Disabled | Prediction-time `BHTResp.history` checkpoint | Train prediction context, then shift actual outcome; no speculative repair needed |
| **C_host — explicit resolved-history mirror** | `specGHR` | Same accepted conditional-branch event as A | Prediction-time checkpoint | `committedGHR` shifts actual; mispredict restores `specGHR` to pre-branch committed state plus actual |

The primary B intentionally keeps prediction-time training indexing. At prediction, its checkpoint contains the then-current resolved-only GHR; using that checkpoint at training updates the entry that produced the prediction. A and B consequently differ in history freshness, not in whether training targets the prediction context.

The repository's original baseline predictor instead trains with the live resolution-time GHR: [branch_predictor.sv lines 93-134](/Users/satya_anandh/Developer/RISCV-Pipeline-Research/rtl/branch_predictor.sv:93). Preserve that behavior only as an optional diagnostic named **B_legacy**. B_legacy answers a different question because it combines non-speculative history with a training-index mismatch. Define its index using the live GHR before shifting the resolving outcome.

C is expected to be close to A. Rocket is single issue and resolves branches in order, so the native carried pre-branch checkpoint and an explicit committed mirror normally identify the same correct prefix on a conditional misprediction. The experiment should test that claim rather than assume an improvement.

## Existing Rocket data flow and insertion points

```mermaid
flowchart LR
    S1[Frontend s1 PC] --> BHT[BHT lookup\nPC hash XOR history hash]
    BHT --> R[BHTResp\nvalue + history checkpoint]
    R --> S2[Frontend s2\nfetch packet predecode]
    S2 -->|accepted conditional branch| ADV[speculative history advance]
    S2 --> FQ[FrontendResp / fetch queue]
    FQ --> IB[IBuf / decode]
    IB --> EX[ex_reg_btb_resp]
    EX --> MEM[mem_reg_btb_resp]
    MEM --> RES[MEM outcome + wrong NPC]
    RES --> TRAIN[PHT train at checkpoint]
    RES --> REC[history repair / committed update]
    RES --> FLUSH[redirect + frontend/IBuf flush]
```

The lookup and `BHTResp` creation are in [`BTB.scala` lines 59-115](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/BTB.scala#L59-L115). `Frontend` requests the BTB/BHT with `s1_pc`, captures its response for `s2`, predecodes the packet, and raises `bht_advance` when the packet is accepted and is not already marked wrong-path: [`Frontend.scala` lines 197-216](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/Frontend.scala#L197-L216) and [lines 270-297](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/Frontend.scala#L270-L297).

The prediction response is part of `FrontendResp`, passes through `IBuf`, and is registered as `ex_reg_btb_resp` and `mem_reg_btb_resp`: [`IBuf.scala` lines 21-27](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/IBuf.scala#L21-L27), [`RocketCore.scala` lines 248-273](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L248-L273), [lines 591-597](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L591-L597), and [lines 647-654](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L647-L654). Resolution and BHT update are in MEM at [`RocketCore.scala` lines 620-636](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L620-L636) and [lines 1114-1119](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L1114-L1119). Native table update and recovery are centralized at [`BTB.scala` lines 301-319](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/BTB.scala#L301-L319).

This path already transports the needed checkpoint. No new pipeline field, ROB, checkpoint RAM, or speculative queue is planned.

## Prospective host-control source modifications

### `src/main/scala/rocket/BTB.scala`

Add a predictor-history mode to `BHTParams`, preferably an enum/sealed configuration rather than independent booleans. Preserve the current native code path as A.

For B, suppress `advanceHistory`. Continue returning current resolved-only history in `BHTResp.history`. On every valid resolved conditional branch, train using the carried checkpoint and then advance the resolved GHR with actual direction. A non-branch redirect does not update history.

For C, split state into `specHistory` and `committedHistory`. `get` indexes with `specHistory` and returns it as the checkpoint. Native `bht_advance` updates `specHistory`. Every accepted resolved conditional branch advances `committedHistory`. On a conditional misprediction, recovery must use the committed value representing the prefix **before the resolving branch**, shifted with the actual outcome. With Chisel register semantics, the right-hand side sees the old committed value, which is useful, but write priority must be explicit. Mispredict recovery must win over a same-cycle younger `bht_advance`.

Retain native handling for non-branch wrong-NPC recovery until the compatibility gates below resolve the intended rule. Native restores the carried checkpoint for such an event. The local SGF restores from committed history when `flush && !update_en`. Those are not automatically equivalent.

Add assertions or verification-only outputs for:

- no B speculative-history write;
- exactly one committed shift per accepted resolved conditional branch in C;
- recovery wins over speculative advance;
- A/C checkpoint equality at the resolving branch under the host-compatible profile;
- no history update from a killed or wrong-path instruction.

### `src/main/scala/rocket/Configs.scala`

Add three fragments that select A, B, or C and apply the same explicit two-bit `BHTParams`. The fragment should replace only `bhtParams`, preserving the surrounding `BTBParams` fields. A should use unmodified native mode with the configured two-bit table.

### `src/main/scala/system/Configs.scala`

Add three named top-level configs, for example `RocketAConfig`, `RocketBConfig`, and `RocketCConfig`, all derived from the same big-core base. Named configs prevent artifact confusion in Mill output and make CI commands reviewable.

### `src/main/scala/rocket/Frontend.scala`

No functional change is needed for the host-compatible A/B/C comparison. C should consume the same `bht_advance` event as A. Add observability only if `BTB.scala` cannot expose enough counts cleanly.

### `src/main/scala/rocket/RocketCore.scala`

The existing BHT update carries `branch`, actual `taken`, `mispredict`, and prediction checkpoint, so basic A/B/C state transitions need no interface change. Add performance/event counters here only if necessary. Any new resolved-history update must be gated by the same valid, non-superseded branch condition as the existing update.

### Test/build collateral

Add named configs to the relevant Mill emulator cross list only if Mill requires enumeration. Add small Chisel/unit tests for B and C transition priority, then run the existing `runnable-riscv-test` suite for all three. Do not alter benchmark binaries, compiler flags, or simulator linkage between variants.

## Mandatory compatibility gates for the current custom SGF

A literal current-SGF drop-in is **not established**. The local module has several semantics that do not map bit-for-bit to Rocket. These gates must be decided and documented before implementation; the plan does not silently “fix” them.

### 1. Prediction acceptance and stalls

Local SGF advances `spec_ghr` whenever the current combinational BTB lookup is a conditional hit and there is no flush: [branch_predictor_sgf.sv lines 124-149](/Users/satya_anandh/Developer/RISCV-Pipeline-Research/rtl/branch_predictor_sgf.sv:124). It has no explicit fetch request/accept handshake. If the PC stalls on a conditional BTB hit, it can shift the same prediction more than once.

Rocket advances only when the predecoded fetch packet actually enqueues (`fq.io.enq.fire`) and is not `wrong_path`. Mapping current SGF onto that event changes literal behavior; this audit does not authorize that change. Gate: choose either **host-compatible accepted-prediction semantics** for the primary study or a separately labeled literal-emulation experiment with a defined repeated-stall rule. The host-control profile uses the native event only to study Rocket itself. Frozen-SGF validation must retain the current repeated-stall behavior or demonstrate that the tested event traces make the distinction irrelevant.

### 2. Branch population and BTB misses

Local SGF speculates only on a BTB hit typed `BTB_BRANCH`. Rocket predecodes fetched instructions and advances history for an accepted conditional branch even if the BTB response is invalid. Restricting C to BTB hits changes the branch population versus A. Gate: primary C must use A's accepted predecoded conditional event. The required frozen-SGF C uses the BTB-hit conditional event and is a separate experiment and cannot be called a controlled A/C recovery comparison.

### 3. JAL inclusion in committed history

The local top connects `update_en = ex2_branch || ex2_jal` and `actual_taken = ex2_branch_taken || ex2_jal`: [rv32i_pipeline_sgf_top.sv lines 170-195](/Users/satya_anandh/Developer/RISCV-Pipeline-Research/rtl/rv32i_pipeline_sgf_top.sv:170). The SGF module advances `committed_ghr` on every `update_en`, so direct JAL contributes a taken bit: [branch_predictor_sgf.sv lines 151-154](/Users/satya_anandh/Developer/RISCV-Pipeline-Research/rtl/branch_predictor_sgf.sv:151). Its speculative history, however, advances only for conditional BTB entries. This creates an intentional-or-accidental asymmetry.

Native Rocket's BHT history is conditional-branch history. Primary C must remain conditional-only to compare with A. The required frozen-SGF B/C pair both retain direct-JAL inclusion in resolved history. Do not call that optional tuning of SGF.

### 4. Unconditional jump flushes

The local top asserts predictor flush for every resolved JAL and JALR, not merely a wrong target: [rv32i_pipeline_sgf_top.sv lines 187-195](/Users/satya_anandh/Developer/RISCV-Pipeline-Research/rtl/rv32i_pipeline_sgf_top.sv:187). Rocket redirects on a wrong NPC and sends a non-branch mispredict to BHT recovery; a correctly predicted unconditional jump does not create the same recovery event. Gate: define whether C follows Rocket's wrong-NPC recovery event or emulates every local unconditional jump flush. The primary controlled variant follows Rocket.

### 5. Counter update source

Local SGF saturates the **live** counter at the checkpoint-derived index: [branch_predictor_sgf.sv lines 115-120 and 173-178](/Users/satya_anandh/Developer/RISCV-Pipeline-Research/rtl/branch_predictor_sgf.sv:115). Native Rocket's two-bit rule calculates the new value from the carried prediction-time counter value. This difference can change learning under aliasing. Primary A/B/C retain native snapshot-value semantics; live-counter training is required in the separate frozen-SGF B/C pair.

### 6. Exceptions, replays, and ordering

Rocket may redirect from MEM for branch/target errors and from WB for replay, exception, return-from-trap, or pipe flush: [`RocketCore.scala` lines 770 and 1078-1083](https://github.com/chipsalliance/rocket-chip/blob/ece7b9ad544b07df39cd13b6fd7236562a26355d/src/main/scala/rocket/RocketCore.scala#L770-L770). Existing `bht_update.valid` excludes an update when `take_pc_wb` supersedes MEM. C's committed history must use that same acceptance rule. A younger branch that is killed by an older exception/replay must never enter committed history.

Before implementation, prove the needed age/order property for the in-order pipeline: any branch allowed to update committed history is valid, is not wrong-path, and is not being annulled by an older redirect. Directed tests should place conditional branches adjacent to exceptions, replays, fence/return redirects, and branch mispredicts. This does not require promising a ROB redesign; it requires reusing the existing valid/kill ordering correctly.

## Validation and measurement plan

First, elaborate all three named configs and run the entire upstream RISC-V ISA suite with the exact current CI command shape:

```bash
nix --experimental-features 'nix-command flakes' develop -c \
  mill -i -j 0 \
  'runnable-riscv-test[freechips.rocketchip.system.TestHarness,freechips.rocketchip.system.RocketAConfig,_,_].run'
```

Repeat for B and C. Build and record the exact Mill `PathRef` for each named emulator; never use the first `emulator` found under `out/`. Run the same benchmark ELF against each exact artifact. Keep the ELF, runtime linker/proxy-kernel choice, simulator flags, seed, maximum-cycle setting, and host environment identical.

Correctness gates:

1. all upstream ISA tests pass for A/B/C;
2. each benchmark produces the same architectural exit status and output;
3. retired instruction count and a commit/trace hash match across A/B/C for deterministic workloads;
4. directed recovery tests cover simultaneous advance/resolve, taken and not-taken mispredict, BTB miss, target mismatch, JAL/JALR, replay, exception, and return-from-trap;
5. assertions show killed instructions never update committed history.

Performance counters per run should include cycles, retired instructions, conditional branches, conditional predictions, accepted speculative advances, BTB hits/misses, direction mispredicts, target mispredicts, history recoveries, and A/C checkpoint disagreements. Report CPI and branch MPKI (`mispredicts / retired_instructions * 1000`), not raw misses alone.

For each workload, report `A`, `B`, and `C` cycles/CPI/MPKI plus ratios. Aggregate ratios with geometric means; do not geometrically average raw MPKI or CPI values. Include arithmetic totals for event counts. Separate warm-up from measured execution or run long enough that identical cold initialization is negligible. Use multiple fixed seeds only if simulator randomness affects timing, and pair seeds across variants.

The acceptance criterion is mechanism validity, not positive speedup. A successful first study may show:

- B loses freshness and increases MPKI versus A/C;
- A and C agree, confirming native checkpoint recovery is equivalent to an explicit committed mirror in this host;
- or a precisely localized divergence exposes a target-redirect, acceptance, or update-priority semantic difference.

Any performance claim must identify which compatibility profile was used. Results from BTB-hit-only speculation, JAL-inclusive committed history, every-JAL flush, or live-counter training must carry separate labels and must not be pooled with the primary host-compatible A/B/C comparison.

## Optional host-control experiment ordering

1. Freeze the two-bit native profile and counter-update policy in a short experiment manifest.
2. Write transition-level tests and assertions for A/B/C before changing state logic.
3. Add mode/config plumbing and named top-level configs.
4. Implement B with speculative advance disabled but prediction-checkpoint training retained.
5. Implement C with a committed mirror, native speculative event, and explicit recovery priority.
6. Pass elaboration, unit transitions, and all ISA suites.
7. Establish retired-state equivalence on a small fixed benchmark set.
8. Run full paired benchmarks and compute CPI/MPKI/geometric ratios.
9. Report this profile only as a host-native history-management ablation. It cannot substitute for the frozen-SGF validation contract below.

This ordering keeps the first external result reviewable and makes Rocket's main limitation scientifically useful: because native A is already close to C, it is a strong control for determining whether the proposed dual-GHR formulation changes behavior at all.


## Required A/B/C contract for validating the current SGF

The above host-control study is useful but insufficient. The following is the actual planned current-SGF validation experiment. Its implementation feasibility is conditional on resolving the event adapter below; no substitute behavior should be introduced to force completion.

| Arm | Frozen definition | Permitted inference |
|---|---|---|
| **A_original** | Untouched pinned Rocket `DefaultConfig`, with its original predictor defaults; record the elaborated configuration. | Established-core context and functional reference. It has a different predictor from B/C, so C/A is not an SGF-only speedup. |
| **B_current_baseline** | The current custom baseline gshare direction algorithm, parameterized/wrapped for the Rocket host without changing its state-transition rules: PHT64, history6, two-bit counters initially `01`, `PC[7:2] XOR resolved_GHR` prediction and live resolution-time-GHR training. | Matched ordinary-history reference for C; reproduces the baseline used in the current project. |
| **C_current_SGF** | Identical B/C predictor capacity, PC indexing, counter initialization, BTB/RAS support, history event population and surrounding host; current SGF speculative/committed history plus per-prediction checkpoint-indexed live-counter training; `CONF_FILTER=0`. | C/B measures the whole current SGF treatment, including checkpointed training. It does not isolate speculative freshness alone. |

For B/C, freeze the same target-predictor support: BTB32 and RAS4 if reusing the current custom predictor module as a sidecar in the existing frontend. This is a predictor-module transplant in both arms, not replacement of Rocket’s fetch queue, instruction cache, decoder or pipeline. It is larger than the small C_host change. If the native BTB/RAS is retained instead, document that as a different matched host-target profile, not reproduction of the full current predictor configuration. Do not give C extra PHT capacity or history length. SGF’s existing additional history/checkpoint state remains part of the mechanism.

The primary experiment must not mix B_current_baseline with C_host. A separate **B_checkpoint** diagnostic may retain prediction-time training while disabling speculative shifts, but is not a replacement for the current baseline; it separates freshness from the current SGF training-index correction. No fourth arm needs implementing for this planning task.

### Frozen transition sequence

1. **Branch prediction:** in the existing Rocket frontend prediction path, query the matched B/C predictor with an explicitly aligned instruction PC. Use current SGF `PC[7:2] XOR spec_ghr` for C and the same XOR with resolved history for B. Do not insert Rocket’s multiplicative history hash. Preserve target-selection priority and predictor reset behavior identically between B/C.
2. **Checkpoint before speculative update:** capture the exact pre-update six-bit history used by C’s lookup, including for predicted-not-taken and BTB-miss instructions that later resolve as branches. The current module exports history continuously. Use Rocket’s existing prediction-response metadata channel, but verify that its fetch-packet PC/history association matches each dynamic instruction; packet-level reuse cannot simply be assumed correct.
3. **Speculative history update:** preserve C’s existing conditional-BTB-hit and `!flush` qualifier with filtering off. The current RTL has no accept enable, so a repeated lookup during a held PC also shifts. Do not add a ready/valid enable and call the result the current SGF. Define which held Rocket lookup corresponds to the predictor clock event and verify this mapping with event traces.
4. **Pipeline propagation:** carry the lookup checkpoint with the matching fetched instruction through `FrontendResp` → fetch queue → `IBuf` → `ex_reg_btb_resp` → `mem_reg_btb_resp`. Existing stall/kill rules must hold or invalidate metadata with the instruction; no stage is added. For an initial uncompressed RV64 workload build, use the same non-compressed binaries in A/B/C to reduce packet-boundary ambiguity without changing the host pipeline. Compressed-instruction support still requires separate verification before claiming generality.
5. **Branch resolution:** use the existing MEM resolution point and valid/kill priority as the host resolution event. Construct the custom predictor’s `update_en` equivalent for resolved conditional branches **or direct JAL**, and `actual_taken` as branch outcome or JAL. JALR does not enter this update stream in the current custom top. Recover the matching checkpoint even for direct JAL, since the current module trains its PHT on that update too.
6. **Correct resolution:** update the live two-bit PHT counter at C’s checkpoint-derived index and shift `committed_ghr` with actual direction. A correctly predicted conditional branch does not shift `spec_ghr` again; retain younger speculative history. B updates its live PHT using the pre-shift resolution-time GHR and then shifts actual direction. This training difference is an existing part of the current mechanism, not a newly invented optimization.
7. **Misprediction/restore:** C’s predictor restore event includes conditional direction mismatch and **every** resolved JAL/JALR. On `flush && update_en`, set `spec_ghr = {old_committed_ghr[4:0], actual_taken}`; on `flush && !update_en`, restore old committed history. Recovery overrides any concurrent speculative shift. Correctly predicted JAL/JALR still cause this predictor-history recovery under the frozen rule. This does not authorize adding pipeline flushes to Rocket: frontend redirect/kill architecture stays native. Predictor-history restore and host architectural redirect must be separate signals.

### Adapter work that must be settled before claiming feasibility

- **Lookup timing:** Rocket looks up at `s1` and predecodes in `s2`; current SGF shifts on a combinational conditional BTB hit. Specify the prediction PC and latch edge, and ensure the checkpoint corresponds to the direction actually consumed. A lookup must not be sampled from the next packet accidentally.
- **History ordering:** demonstrate in-order accepted resolution and exclusion of older-redirect-killed branches. “Committed” in current SGF means resolved, not architectural retirement. Do not change it to WB retirement just to simplify exceptions.
- **Unconditional control flow:** distinguish predictor-local flush from Rocket’s actual redirect. The current custom top redirects differently from Rocket; reproducing those pipeline bubbles would violate the no-pipeline-redesign boundary. Report this unavoidable host difference rather than claiming cycle-for-cycle custom-core equivalence.
- **Native extra events:** exceptions, replays, target-only misses, fence/trap returns and compressed packets have no complete one-to-one custom-interface specification. Preserve Rocket’s functional redirection; define and verify predictor-local event mapping before implementation. If the mapping requires new history rules, stop that profile as incompatible rather than introduce new SGF behavior.
- **State initialization and RAS:** the current baseline and SGF also differ in RAS push/flush priority. A full unchanged-module transplant carries that existing difference; a direction-only study must hold host RAS policy constant and disclose the narrower treatment. Do not attribute target/RAS changes to history freshness.

The exact prospective files are `src/main/scala/rocket/BTB.scala` (matched gshare/mode wrapper or sidecar interface), `Frontend.scala` (lookup/response adapter), `RocketCore.scala` (resolved conditional/JAL/JALR and predictor-restore event wiring), and the Rocket/system configuration files. `IBuf.scala` and prediction-response bundles may need widening or ownership fixes if the native packet checkpoint cannot represent the frozen instruction checkpoint. `build.sc` needs source/config registration if wrapping synthesizable Verilog. Reuse the current modules only as read-only source references or isolated copies; do not edit this project's canonical RTL.

This adapter is **moderate–high difficulty**, rather than the low–moderate C_host change. The recommendation is consequently staged: Rocket offers the best existing metadata and maintained reference flow, but a faithful current-SGF port is not yet proven. The first future implementation milestone must be an event/state trace match against the frozen custom predictors, before benchmark claims. If that cannot be achieved within the existing frontend interfaces, record the incompatibility; do not substitute C_host and call SGF validated.

### Full-suite execution requirement

After adapter conformance and upstream ISA tests, rebuild all ten current workloads for the selected host: `bench_branch_heavy`, `coremark`, `aha-mont64`, `crc32`, `edn`, `huffbench`, `sglib-combined`, `statemate`, `matmult-int`, `nettle-aes`. Use identical ELF files, inputs, compiler flags, runtime/linker, cache/memory configuration and measurement windows across A/B/C. The custom hex images and memory-mapped result protocol cannot simply be reused on Rocket. Check real workload outputs/CRC where available, not just CoreMark iteration count.

For every workload verify identical retired instruction and branch counts, output/result signatures and architectural trace hashes between matched B/C; compare A too under the same runtime. Record cycles, mispredictions separated into direction/target, MPKI and CPI. Report C/B and C/A separately and geomean speedup over the complete suite, including every workload regression. If instruction counts vary because the runtime reads clocks or executes a different error/exit path, repair the measurement setup rather than accept unequal work. Select no configuration from CoreMark alone. No positive performance result is assumed.

# CVA6 SGF feasibility audit

## Audit basis and verdict

This is a read-only audit of upstream `openhwgroup/cva6` `master` at commit [`81245a47fad8fe1a5d562d953ef2662e099def76`](https://github.com/openhwgroup/cva6/tree/81245a47fad8fe1a5d562d953ef2662e099def76), authored 2026-09-15 22:49:20 +01:00 (committed 2026-09-15 23:49:20 +02:00), “Fix hgatp unsupported mode writes (#3552).” The checkout was a fresh depth-1 clone from the official repository at `/tmp/sgf-external-cva6`; no RTL was changed and no build or benchmark was run.

**Verdict: feasible, but a poor-to-moderate SGF integration target (high difficulty).** CVA6 already has a clean execute-to-frontend resolution path and carries prediction metadata through fetch, decode, the scoreboard, issue, and execute. Those are favorable. The selected CV64A6 predictor, however, has no global history at all; the alternative two-level predictor has *private per-PC history*, not global history. Therefore both experiment B and experiment C require a new matched gshare predictor. C additionally needs prediction-time history metadata to survive a queued frontend and several pipeline registers. The integration is still local enough to avoid replacing the frontend: add a predictor beside `bht.sv`, preserve CVA6 predecode/target/RAS/BTB behavior, and widen its existing prediction metadata.

The project is active rather than abandoned: the audited HEAD is four days older than this audit, the official repository exposes current CI and documentation badges, and its README directs contributors to the issue tracker and project board ([README lines 1–10](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/README.md#L1-L10), [101–110](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/README.md#L101-L110)). The official manual calls CVA6 a configurable family curated by OpenHW Group, while warning that only some configurations receive complete verification ([official Introduction](https://docs.openhwgroup.org/projects/cva6-user-manual/01_cva6_user/Introduction.html)). That makes an experimental branch-predictor fork credible, but upstream-grade verification is substantial.

## Selected configuration and pipeline organization

Use the named target **`cv64a6_imafdc_sv39`**. It is the repository's default target in the broad benchmark script ([`benchmark.sh` lines 28–35](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/verif/regress/benchmark.sh#L28-L35)) and gives the least complicated research baseline: 64-bit, `SuperscalarEn=0`, one issue port after configuration derivation, 32-bit fetch width, and two possible compressed instructions per fetch. The config has an 8-entry scoreboard, 2-entry RAS, 32-entry indirect-jump BTB, and 128-entry BHT; it selects `BPType=BHT` ([config lines 56–64](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/include/cv64a6_imafdc_sv39_config_pkg.sv#L56-L64), [78–86](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/include/cv64a6_imafdc_sv39_config_pkg.sv#L78-L86), [114–126](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/include/cv64a6_imafdc_sv39_config_pkg.sv#L114-L126)). `build_config_pkg.sv` derives one issue port from `SuperscalarEn=0`, a 32-bit fetch, and `INSTR_PER_FETCH=2` because RVC is enabled ([lines 48–54](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/include/build_config_pkg.sv#L48-L54), [188–191](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/include/build_config_pkg.sv#L188-L191)). The config text says `NrCommitPorts=2`; this does not make the core dual issue.

The upstream README calls CVA6 a **six-stage, single-issue, in-order** CPU ([README lines 1–5](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/README.md#L1-L5)). The design manual names the major pipeline modules FRONTEND, DECODE, ISSUE, EXECUTE, and COMMIT, with the frontend itself implementing PC-generation and fetch ([architecture lines 19–33](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/docs/design/design-manual/source/architecture.adoc#L19-L33), [frontend lines 20–27](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/docs/design/design-manual/source/cva6_frontend.adoc#L20-L27)). A useful operational naming is therefore **PC-gen → fetch → decode → issue/read-operands → execute → commit**. Issue and retirement are in order, while functional-unit writeback may complete out of order through the scoreboard ([issue-stage lines 42–59](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/docs/03_cva6_design/issue_stage.md#L42-L59)).

Do not silently substitute CV32A65X. That config is dual issue (`SuperscalarEn=1`), has no BTB (`BTBEntries=0`), and still selects the ordinary BHT ([CV32A65X config lines 21–29](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/include/cv32a65x_config_pkg.sv#L21-L29), [65–69](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/include/cv32a65x_config_pkg.sv#L65-L69)). It introduces two-wide checkpoint ordering questions without providing a global-history predictor.

## Existing prediction algorithm: no actual global history

The selected `BHT` is a direct PC-indexed table. A PC slice selects a row; each instruction slot holds a valid bit and one 2-bit saturating counter, whose MSB is the direction prediction ([`bht.sv` lines 44–65](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/bht.sv#L44-L65), [72–100](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/bht.sv#L72-L100)). Resolution in execute trains that PC's counter. There is no GHR, no XOR with history, no speculative history, and no prediction-time checkpoint.

The enum labels the other option `PH_BHT` (“Private History Bimodal predictor”) ([`config_pkg.sv` lines 38–42](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/include/config_pkg.sv#L38-L42)). `bht2lvl.sv` proves that its history is embedded in every PC/slot entry, selects one of `2^BHTHist` counters local to that entry, and shifts only that entry's history on resolution ([lines 27–54](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/bht2lvl.sv#L27-L54), [57–84](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/bht2lvl.sv#L57-L84), [86–112](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/bht2lvl.sv#L86-L112)). It is local/private history, not gshare and not an “actual global history” baseline. Neither audited named config selects it.

The rest of prediction is conventional and should stay intact. `instr_scan.sv` predecodes control flow. In `frontend.sv`, RAS predicts returns, BTB predicts non-return JALR targets, direct jumps compute their immediate target, and conditional branches use BHT direction with backward-taken/forward-not-taken fallback when the BHT entry is invalid ([frontend lines 210–220](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/frontend.sv#L210-L220), [236–301](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/frontend.sv#L236-L301)). The BTB is only used here for indirect JALR targets; conditional-branch targets come from the decoded immediate. This matters if “conditional BTB prediction” in the SGF specification literally requires a tagged conditional BTB hit: CVA6 has no such event, and satisfying that literal requirement would expand scope into a frontend/BTB redesign. The minimal faithful adaptation triggers speculative-history advance when an identified conditional branch prediction is successfully accepted by the instruction queue, while retaining the immediate target path.

## Exact prediction, resolution, training, and recovery paths

Prediction lives in:

- [`core/frontend/frontend.sv`](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/frontend.sv#L125-L176): predecode integration, direction/target selection, next-PC selection, and predictor instances. It converts `resolved_branch_i` into a BHT update on every resolved conditional branch and a BTB update only for mispredicted non-return JALR ([lines 321–339](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/frontend.sv#L321-L339)).
- [`core/frontend/bht.sv`](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/bht.sv#L22-L42): selected direction predictor.
- [`core/frontend/btb.sv`](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/btb.sv#L27-L47): indirect target predictor; PC-indexed and untagged in the ASIC implementation ([lines 147–170](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/btb.sv#L147-L170)).
- [`core/frontend/ras.sv`](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/ras.sv#L16-L35): return-address stack.
- [`core/frontend/instr_queue.sv`](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/instr_queue.sv#L96-L120): queues instruction prediction type/valid separately from the predicted-address FIFO. It reconstructs the `branch_predict` metadata at output ([lines 324–389](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/instr_queue.sv#L324-L389)).

Resolution is combinational in [`core/branch_unit.sv`](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/branch_unit.sv#L56-L112), instantiated as a combinational branch unit in [`core/ex_stage.sv` lines 328–379](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/ex_stage.sv#L328-L379). It calculates actual target and taken outcome, declares a conditional branch misprediction when the ALU comparison differs from whether metadata says `cf==Branch`, and detects JALR target/no-prediction misses. `resolved_branch_o` contains valid, PC, corrected target, mispredict, actual taken, and control-flow type ([`cva6.sv` lines 133–144](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/cva6.sv#L133-L144)). This signal fans directly to the frontend and controller ([`cva6.sv` lines 703–725](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/cva6.sv#L703-L725)).

On a misprediction, the controller flushes the frontend and unissued instructions, but not the executing/older state ([`controller.sv` lines 92–118](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/controller.sv#L92-L118)). The frontend kills both I-cache pipeline stages immediately and chooses the resolved target as `npc_d` ([`frontend.sv` lines 306–319](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/frontend.sv#L306-L319), [341–387](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/frontend.sv#L341-L387)). Because `icache_dreq_o.vaddr` remains the current `fetch_address` in that combinational evaluation and `npc_q` takes `npc_d` at the next edge, the corrected fetch request appears **one rising edge after execute resolution**. This is recovery-path latency, not the complete branch-misprediction penalty.

## No-stall prediction-to-resolution timing

For the selected non-FPGA config, the best-case path is **three rising edges from the cycle in which frontend direction/target prediction is formed to the cycle in which execute asserts resolution**:

1. Edge 1 writes the predicted instruction into the non-fall-through instruction FIFO (`FALL_THROUGH` defaults to zero) ([`instr_queue.sv` lines 471–492](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/instr_queue.sv#L471-L492), [`cva6_fifo_v3.sv` lines 16–24](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/cva6_fifo_v3.sv#L16-L24)).
2. Edge 2 captures decoded metadata in the ID/issue register ([`id_stage.sv` lines 369–379](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/id_stage.sv#L369-L379), [441–478](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/id_stage.sv#L441-L478)).
3. Edge 3 captures operands, PC, branch valid, and prediction metadata into the issue/execute registers; execute then resolves combinationally ([`issue_read_operands.sv` lines 1037–1089](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/issue_read_operands.sv#L1037-L1089), [`ex_stage.sv` lines 353–379](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/ex_stage.sv#L353-L379)).

This count assumes empty queues, ready handshakes, an I-cache response already present for the prediction cycle, no dependency stall, and immediate issue. It deliberately does **not** claim a three-cycle misprediction penalty. Refill latency, queue state, cache handshakes, and the extra edge before the corrected request all affect observed lost cycles.

## Recommended A/B/C experiment

### A — upstream original

Use unmodified `cv64a6_imafdc_sv39`: 128-entry PC-indexed bimodal BHT, existing BTB/RAS/static fallback. A is a useful upstream reference, but it differs from B/C in both predictor algorithm and SGF behavior. Therefore **A versus C is not an SGF-only comparison**.

### B — matched non-speculative gshare

Add one new gshare implementation and configure it in non-speculative mode. Use the same PHT size, counter initialization, PC hash, history length, training event, target path, and RTL module as C. Index prediction with `PC_index XOR committed_GHR`; train at execute resolution with the **prediction-time history checkpoint** carried with the branch; shift committed GHR with the actual outcome at resolution. Do not update speculative history at prediction, and do not perform recovery. Carrying the checkpoint in B even though current committed history will usually match keeps the training interface and storage exactly matched.

### C — SGF

Use the same gshare module and PHT as B with the requested semantics:

- On successful instruction-queue acceptance of each recognized conditional-branch prediction, checkpoint the history used for its PHT lookup and shift speculative GHR with the predicted direction. Gate on `instr_queue_consumed[i]`, not merely combinational predecode, so a stall or replay cannot shift twice.
- On every resolved conditional branch, train `PHT[PC_index XOR checkpoint]` and shift committed GHR with the actual outcome.
- On a correct prediction, leave speculative GHR intact because it may already include younger predictions.
- On a misprediction/flush, discard younger speculative history and set speculative GHR to **the committed history before this branch, shifted with this branch's actual outcome**. Equivalently, update committed history with actual and restore speculative history to that resulting value in the same transition.
- Set `CONF_FILTER=0`: no confidence table, threshold, or confidence gating exists in B or C.

The metadata checkpoint must be captured for predicted-not-taken conditionals too. CVA6 currently represents a taken conditional prediction with `cf=Branch, valid=1`, while a not-taken prediction has no valid control-flow redirect ([`frontend.sv` lines 270–287](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/frontend/frontend.sv#L270-L287)). Consequently, putting the checkpoint only in the predicted-address FIFO would lose not-taken branches. Add checkpoint bits to the per-instruction `instr_data_t` path, then place them in `branchpredict_sbe_t`. That packed struct already flows wholesale through `fetch_entry_t`, decoder output, scoreboard entry, issue/read-operands, and execute ([`cva6.sv` lines 34–41](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/cva6.sv#L34-L41), [84–117](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/cva6.sv#L84-L117); [`decoder.sv` lines 190–198](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/decoder.sv#L190-L198); [`scoreboard.sv` lines 149–180](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/scoreboard.sv#L149-L180)). `branch_unit.sv` should copy it into the widened resolution record for frontend training/recovery.

This design avoids frontend replacement. It replaces only conditional direction selection/training for B/C; direct target calculation, indirect BTB, RAS, cache interface, queueing, controller flush, and branch comparison remain upstream behavior.

## Concrete likely RTL/file changes (implementation estimate only)

Required or very likely:

- `core/frontend/gshare.sv` — new shared B/C PHT, committed/speculative GHR, checkpoint-indexed training, and C recovery.
- `core/frontend/frontend.sv` — instantiate/select gshare, create per-slot checkpoints, gate speculative shifts with `instr_queue_consumed`, and connect execute resolution.
- `core/frontend/instr_queue.sv` — add per-instruction checkpoint input/storage/output so not-taken branches retain it.
- `core/cva6.sv` — widen `branchpredict_sbe_t` and `bp_resolve_t` with checkpoint/history metadata.
- `core/branch_unit.sv` — copy the incoming prediction checkpoint into resolution.
- `core/issue_read_operands.sv` — replace the hand-built zero concatenations at lines 1044 and 1074 with width-safe `'0` initialization after widening the struct.
- `core/include/config_pkg.sv` — add gshare predictor/mode configuration and history/PHT parameters (or explicit `GSHARE_NONSPEC` and `GSHARE_SGF` enum values).
- `core/include/build_config_pkg.sv` — propagate any new user config fields into the derived config.
- `core/include/cv64a6_imafdc_sv39_config_pkg.sv` or, preferably, two new research config packages — select B and C without editing A.
- Build manifests: `Bender.yml`, `core/Flist.cva6`, and `Flist.ariane`; these currently list the frontend predictors ([`Bender.yml` lines 149–156](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/Bender.yml#L149-L156), [`core/Flist.cva6` lines 176–183](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/Flist.cva6#L176-L183), [`Flist.ariane` lines 85–102](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/Flist.ariane#L85-L102)). Check `src_files.yml` too if that legacy packaging flow is in scope.

No functional edits should be necessary in `decoder.sv`, `id_stage.sv`, `scoreboard.sv`, or `issue_stage.sv` because they copy the packed prediction record. They remain critical verification points. `controller.sv` also need not change if gshare performs recovery directly from `resolved_branch_i`; its existing mispredict flush is sufficient.

## Simulator and benchmark commands (documented, not run)

The official quick setup requires recursive submodules, the repository's RISC-V GCC toolchain, CMake ≥3.14, `help2man`, `device-tree-compiler`, Python requirements, and the project's custom Spike and Verilator ([README lines 15–62](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/README.md#L15-L62)). The shallow audit clone does **not** have initialized submodules. The checked-in installer pins Verilator v5.008 ([`install-verilator.sh` lines 18–22](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/verif/regress/install-verilator.sh#L18-L22)); Spike comes from the vendorized `core-v-verif` submodule ([`install-spike.sh` lines 15–33](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/verif/regress/install-spike.sh#L15-L33)).

Documented setup/smoke flow:

```sh
git submodule update --init --recursive
export RISCV=/path/to/cva6/riscv/toolchain
pip3 install -r verif/sim/dv/requirements.txt
export DV_SIMULATORS=veri-testharness,spike
bash verif/regress/smoke-tests.sh
```

For the recommended 64-bit baseline, Dhrystone plus the checked-in RISC-V benchmark set is exposed by:

```sh
export RISCV=/path/to/cva6/riscv/toolchain
export DV_SIMULATORS=veri-testharness,spike
export DV_TARGET=cv64a6_imafdc_sv39
bash verif/regress/benchmark.sh
```

That script runs Dhrystone, median, matrix multiply, qsort, rsort, towers, vvadd, and related programs through `verif/sim/cva6.py` ([`benchmark.sh` lines 32–69](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/verif/regress/benchmark.sh#L32-L69)). For a shorter functional check, the target-specific regression provides exact `cva6.py` invocations and a hello-world compile ([`cv64a6_imafdc_tests.sh` lines 52–67](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/verif/regress/cv64a6_imafdc_tests.sh#L52-L67)). The simulation tutorial documents `veri-testharness` and Spike trace comparison behavior ([`running_sim.md` lines 1–45](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/tutorials/running_sim.md#L1-L45)).

The checked-in `coremark.sh` currently defaults to **CV32A65X/hwconfig**, not the recommended CV64 target ([lines 21–41](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/verif/regress/coremark.sh#L21-L41), [87–98](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/verif/regress/coremark.sh#L87-L98)). Do not report its results as CV64A6 without first creating/validating equivalent CV64 compile flags and target selection. For A/B/C, build separate target names or clean between configurations, hold binaries, simulator flags, seed, and tool versions fixed, and collect cycles plus conditional-branch/mispredict counters. None of these commands were executed during this audit.

## Why this is a poor fit despite feasibility

The central mismatch is architectural: SGF studies speculative *global* history, while CVA6's baseline is history-free bimodal and its optional two-level design is private-history. Adding gshare for both B and C is therefore mandatory, and A cannot serve as B. Prediction happens only after instruction data returns and is predecoded, rather than from a tagged conditional BTB ahead of fetch. The frontend has multiple instruction and predicted-address FIFOs (depths 4 and 2 respectively; [`ariane_pkg.sv` lines 169–170](https://github.com/openhwgroup/cva6/blob/81245a47fad8fe1a5d562d953ef2662e099def76/core/include/ariane_pkg.sv#L169-L170)), so history must advance on an accepted prediction and checkpoint data must remain aligned through replay and flush. The source/configuration and verification surface is much larger than a small teaching core.

There are compensating advantages. Conditional resolution already returns PC, actual direction, corrected target, and mispredict directly to the frontend; packed prediction metadata already traverses the entire branch path; mispredict recovery already flushes younger frontend/unissued work; and the single-issue CV64 configuration removes same-cycle ordering ambiguity. Thus the project is implementable without a frontend rewrite, but it is not the lowest-risk core for isolating SGF.

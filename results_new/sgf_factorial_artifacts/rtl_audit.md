# Custom-core predictor RTL audit for the 2×2 ablation

## Canonical variants and minimal change

| Variant | Prediction GHR | PHT training GHR | Canonical source |
|---|---|---|---|
| A | resolved `ghr` | live resolved `ghr` | `rtl/branch_predictor.sv` and each baseline top |
| B | resolved `committed_ghr` | prediction-time checkpoint of `committed_ghr` | new ablation predictor with existing checkpoint-carrying top |
| C | speculative `spec_ghr` | live resolved `committed_ghr` | new ablation predictor with existing checkpoint-carrying top |
| D | speculative `spec_ghr` | prediction-time checkpoint of `spec_ghr` | `rtl/branch_predictor_sgf.sv` and each SGF top, `CONF_FILTER=0` |

Keep A and D on their current RTL source paths for exact canonical reproduction. The SGF tops are otherwise line-for-line equivalent to the corresponding baseline tops except for module name, predictor instance/ports, and three standalone 6-bit checkpoint pipeline registers. Thus, B and C can instantiate a separate predictor from the SGF top's existing checkpoint wiring, without modifying stage registers or pipeline structure. Parameterize the new predictor with two **independent** selections: prediction history (`committed_ghr` or `spec_ghr`) and training history (`committed_ghr` or `ghr_checkpoint_in`). With resolved prediction, drive `ghr_checkpoint_out=committed_ghr` and disable speculative shifts/recovery. With speculative prediction, keep the SGF shift/recovery exactly. B/C training choice should affect only `pht_update_idx`; BTB, RAS, PHT counter transitions, and both history updates otherwise follow canonical behavior.

## Files and signals

* `rtl/branch_predictor.sv`: canonical A. `ghr` is six bits because `PHT_DEPTH=64`. Prediction index is `pc_if[7:2] ^ ghr`; update index is `update_pc[7:2] ^ ghr`. Nonblocking assignment semantics mean a simultaneous prediction and resolution see the **pre-edge** `ghr`, while the update shifts the actual outcome after the edge. PHT counters reset to `2'b01` and saturate at `00`/`11`. BTB is 32 entries, RAS is four entries.
* `rtl/branch_predictor_sgf.sv`: canonical D. `pht_predict_idx=pc_if[7:2] ^ spec_ghr`; `ghr_checkpoint_out=spec_ghr`; `pht_update_idx=update_pc[7:2] ^ ghr_checkpoint_in`. `committed_ghr` shifts at resolution. `spec_ghr` shifts on a BTB-hit conditional-branch prediction, unless `flush` (or `CONF_FILTER` suppresses it). On flush, `spec_ghr` is restored to committed history, including the current outcome if `update_en` is also high. `flush_ghr` is an unused input. Default `CONF_FILTER=0`; instantiate D explicitly with 0 if desired for audit clarity.
* Six-stage metadata: `rtl/rv32i_pipeline_sgf_top.sv`: `if_ghr_checkpoint` at IF, then `id_ghr_checkpoint` (`if_id_flush` clears, `if_id_stall` holds), `ex1_ghr_checkpoint` (`id_ex1_flush` clears, `id_ex1_stall` holds), `ex2_ghr_checkpoint` (`ex1_ex2_flush` clears, `mdu_stall` holds). Top output `ex2_ghr_checkpoint` feeds predictor update.
* Seven-stage metadata: `rtl_7stage/rv32i_pipeline_7stage_sgf_top.sv`; same chain begins at IF2 (`if2_ghr_checkpoint`) and uses the same clears/holds. `rtl_7stage/pipe_if1_if2.sv` is unchanged.
* Eight-stage metadata: `rtl_8stage/rv32i_pipeline_8stage_sgf_top.sv`; same IF2-to-EX2 chain. `rtl_8stage/pipe_if1_if2.sv` and `pipe_mem1_mem2.sv` are unchanged.
* Canonical baseline tops: `rtl/rv32i_pipeline_top.sv`, `rtl_7stage/rv32i_pipeline_7stage_top.sv`, `rtl_8stage/rv32i_pipeline_8stage_top.sv`. Canonical SGF tops have matching names with `_sgf_top`.

## Semantics that must stay fixed

1. All tops drive `update_en=ex2_branch || ex2_jal`, `actual_taken=ex2_branch_taken || ex2_jal`, `update_pc=ex2_pc`, and `update_type=BTB_BRANCH` for conditional branches or `BTB_JAL` for JAL. **JAL shifts the resolved GHR and trains the PHT** in both canonical designs. JALR triggers predictor flush but does not shift resolved history or train PHT. Do not restrict PHT training to conditional branches in the ablation.
2. SGF speculative shifts use `is_conditional_branch=btb_hit && btb_type==BTB_BRANCH`. An unseen branch, JAL, JALR, and a BTB entry of another type do not shift speculative history at prediction. The shift is not additionally gated by pipeline stall or instruction validity. In seven/eight stages, `if2_redirect` is gated by `!pc_stall`, but the predictor's speculative shift is not. Preserve this for C/D equivalence.
3. Predictor flush is `ex2_mispredict || ex2_jal || ex2_jalr`. Trap and MRET flush pipeline registers through hazard control but do not assert predictor `flush`. The `flush` assignment takes precedence over speculative shift; on simultaneous `flush && update_en`, recovery includes `actual_taken`.
4. RAS push connections are `id_ras_push && !if_id_flush` in six stages and also `&& !if_id_stall` in seven/eight stages. SGF predictor adds an internal `!flush` check to RAS push, whereas baseline does not; with these top connections, every predictor flush asserts `if_id_flush`, so that internal difference has no effective push event in the integrated pipelines. Keep the same BTB/RAS implementation and connections for B/C and check equality in benchmark outputs.
5. Checkpoint registers follow the instruction rather than sampling the live history at EX2. A hold during stall and a clear during flush are necessary. The EX2 checkpoint register specifically holds on `mdu_stall`, matching the EX1/EX2 stage register's control.

## Suggested equivalence checks

Compare A with the existing baseline command and D with the existing SGF command on all stages/workloads. For a focused RTL trace, in B check `pht_predict_idx` and `ghr_checkpoint_out` against A's resolved GHR each cycle; in C check speculative prediction/restore against D while `pht_update_idx` matches A's live resolved-history formula. Check all four variants have identical retired instruction count, branch count, and checksum per matched workload before interpreting performance.

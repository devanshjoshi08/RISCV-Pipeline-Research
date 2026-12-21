// Simulation-only gshare predictor for the SGF-fix continuation study.
// Same tables, sizes, initialisation, BTB/RAS behaviour and PHT counter logic
// as rtl/branch_predictor_sgf.sv. The history/training variant is chosen at
// run time with plusargs, so one build per pipeline depth covers every arm:
//
//   +SPEC=<0|1>   prediction history: 0 = resolved (committed_ghr), 1 = speculative (spec_ghr)
//   +CKPT=<0|1>   PHT training index: 0 = live committed_ghr, 1 = forwarded checkpoint
//   +GATE=<0|1>   0 = legacy speculative shift (every cycle the branch is in the
//                     fetch stage, !flush only; restore only on predictor flush)
//                 1 = shift once, when the fetch-stage instruction is accepted
//                     into IF/ID (!if_id_stall && !if_id_flush); restore spec_ghr
//                     on every IF/ID squash, including trap/mret
//   +EVSET=<0|1|2> history event set
//                 0 = legacy: spec shifts on BTB-hit conditional branches only;
//                     committed shifts on conditional branches + JAL
//                 1 = conditional branches only, both histories; spec shifts for
//                     every conditional branch identified by fetch-stage predecode
//                     (opcode 1100011), BTB hit or miss, with its predicted direction
//                 2 = conditional branches + JAL, both histories; spec additionally
//                     shifts a 1 for every predecoded JAL (opcode 1101111)
//   +HIST=<1..6>  history bits used in the PC-XOR index (zero-extended); default 6
//
// With SPEC=1 CKPT=1 GATE=0 EVSET=0 HIST=6 this is bit-identical in behaviour
// to rtl/branch_predictor_sgf.sv (CONF_FILTER=0); with SPEC=0 CKPT=1 EVSET=0 it
// is the factorial study's B arm; with SPEC=0 CKPT=0 EVSET=0 it is the
// baseline gshare (A). The study verifies those three reproductions.

import pkg_riscv::*;

module branch_predictor_fix #(
  parameter PHT_DEPTH  = 64,
  parameter BTB_DEPTH  = 32,
  parameter RAS_DEPTH  = 4
)(
  input  logic        clk, rst_n,
  input  logic [31:0] pc_if,
  output logic        predict_taken,
  output logic [31:0] predict_target,
  output logic        predict_valid,
  output logic [$clog2(PHT_DEPTH)-1:0] ghr_checkpoint_out,
  // fetch-stage metadata (added for this study)
  input  logic [31:0] fetch_instr,   // instruction in the predicting stage
  input  logic        fetch_accept,  // it moves into IF/ID this cycle
  input  logic        squash,        // IF/ID flush (mispredict, jal, jalr, trap, mret)
  input  logic        ras_push_en,
  input  logic [31:0] ras_push_addr,
  input  logic        update_en,
  input  logic [31:0] update_pc,
  input  logic        actual_taken,
  input  logic [31:0] actual_target,
  input  btb_type_t   update_type,
  input  logic [$clog2(PHT_DEPTH)-1:0] ghr_checkpoint_in,
  input  logic        flush,
  input  logic [1:0]  flush_ras_ptr,
  input  logic [$clog2(PHT_DEPTH)-1:0] flush_ghr,
  output logic [1:0]  ras_ptr_out
);
  localparam PHT_IDX = $clog2(PHT_DEPTH);
  localparam BTB_IDX = $clog2(BTB_DEPTH);
  localparam BTB_TAG = 32 - BTB_IDX - 2;

  int cfg_spec, cfg_ckpt, cfg_gate, cfg_evset, cfg_hist;
  logic [PHT_IDX-1:0] hmask;
  initial begin
    if (!$value$plusargs("SPEC=%d", cfg_spec))   cfg_spec = 1;
    if (!$value$plusargs("CKPT=%d", cfg_ckpt))   cfg_ckpt = 1;
    if (!$value$plusargs("GATE=%d", cfg_gate))   cfg_gate = 0;
    if (!$value$plusargs("EVSET=%d", cfg_evset)) cfg_evset = 0;
    if (!$value$plusargs("HIST=%d", cfg_hist))   cfg_hist = PHT_IDX;
    if (cfg_hist < 1 || cfg_hist > PHT_IDX) $fatal(1, "HIST out of range");
    hmask = PHT_IDX'((1 << cfg_hist) - 1);
    $display("FIXCFG SPEC=%0d CKPT=%0d GATE=%0d EVSET=%0d HIST=%0d",
             cfg_spec, cfg_ckpt, cfg_gate, cfg_evset, cfg_hist);
  end

  logic [PHT_IDX-1:0] spec_ghr, committed_ghr;
  logic [1:0] pht [0:PHT_DEPTH-1];
  logic               btb_valid  [0:BTB_DEPTH-1];
  logic [BTB_TAG-1:0] btb_tag    [0:BTB_DEPTH-1];
  logic [31:0]        btb_target [0:BTB_DEPTH-1];
  btb_type_t          btb_type   [0:BTB_DEPTH-1];
  logic [31:0] ras [0:RAS_DEPTH-1];
  logic [1:0]  ras_ptr;
  assign ras_ptr_out = ras_ptr;

  // ---------------- prediction ----------------
  logic [PHT_IDX-1:0] prediction_ghr, pht_predict_idx;
  logic [BTB_IDX-1:0] btb_predict_idx;
  logic [BTB_TAG-1:0] btb_predict_tag;
  logic btb_hit, pht_taken;
  assign prediction_ghr     = (cfg_spec != 0) ? spec_ghr : committed_ghr;
  assign ghr_checkpoint_out = prediction_ghr;
  assign pht_predict_idx    = pc_if[PHT_IDX+1:2] ^ (prediction_ghr & hmask);
  assign btb_predict_idx    = pc_if[BTB_IDX+1:2];
  assign btb_predict_tag    = pc_if[31:BTB_IDX+2];
  assign btb_hit   = btb_valid[btb_predict_idx] && (btb_tag[btb_predict_idx] == btb_predict_tag);
  assign pht_taken = pht[pht_predict_idx][1];

  always_comb begin
    predict_valid = btb_hit;
    if (btb_hit && btb_type[btb_predict_idx] == BTB_RET) begin
      predict_taken  = 1'b1;
      predict_target = ras[ras_ptr - 2'd1];
    end else if (btb_hit && (btb_type[btb_predict_idx] == BTB_JAL ||
                             btb_type[btb_predict_idx] == BTB_CALL)) begin
      predict_taken  = 1'b1;
      predict_target = btb_target[btb_predict_idx];
    end else begin
      predict_taken  = btb_hit & pht_taken;
      predict_target = btb_target[btb_predict_idx];
    end
  end

  // ---------------- speculative-history event ----------------
  logic fetch_is_cond, fetch_is_jal, btb_hit_cond;
  assign fetch_is_cond = (fetch_instr[6:0] == 7'b1100011);
  assign fetch_is_jal  = (fetch_instr[6:0] == 7'b1101111);
  assign btb_hit_cond  = btb_hit && (btb_type[btb_predict_idx] == BTB_BRANCH);

  logic spec_event, spec_bit;
  always_comb begin
    spec_event = 1'b0;
    spec_bit   = predict_taken;
    case (cfg_evset)
      0: spec_event = btb_hit_cond;
      1: spec_event = fetch_is_cond;
      default: begin
        spec_event = fetch_is_cond || fetch_is_jal;
        spec_bit   = fetch_is_jal ? 1'b1 : predict_taken;
      end
    endcase
  end

  logic spec_shift, spec_restore;
  assign spec_shift   = (cfg_gate != 0) ? (spec_event && fetch_accept && !squash && !flush)
                                        : (spec_event && !flush);
  assign spec_restore = (cfg_gate != 0) ? (squash || flush) : flush;

  // ---------------- committed-history event ----------------
  logic update_is_cond, commit_event;
  assign update_is_cond = update_en && (update_type == BTB_BRANCH);
  assign commit_event   = (cfg_evset == 1) ? update_is_cond : update_en;

  // ---------------- training ----------------
  logic [PHT_IDX-1:0] training_ghr, pht_update_idx;
  logic [BTB_IDX-1:0] btb_update_idx;
  logic [BTB_TAG-1:0] btb_update_tag;
  assign training_ghr   = (cfg_ckpt != 0) ? ghr_checkpoint_in : committed_ghr;
  assign pht_update_idx = update_pc[PHT_IDX+1:2] ^ (training_ghr & hmask);
  assign btb_update_idx = update_pc[BTB_IDX+1:2];
  assign btb_update_tag = update_pc[31:BTB_IDX+2];

  integer i;
  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      spec_ghr <= '0; committed_ghr <= '0; ras_ptr <= '0;
      for (i = 0; i < PHT_DEPTH; i++) pht[i] <= 2'b01;
      for (i = 0; i < BTB_DEPTH; i++) btb_valid[i] <= 1'b0;
      for (i = 0; i < RAS_DEPTH; i++) ras[i] <= '0;
    end else begin
      if (cfg_spec != 0 && spec_shift)
        spec_ghr <= {spec_ghr[PHT_IDX-2:0], spec_bit};

      if (commit_event)
        committed_ghr <= {committed_ghr[PHT_IDX-2:0], actual_taken};

      if (cfg_spec != 0 && spec_restore) begin
        if (commit_event) spec_ghr <= {committed_ghr[PHT_IDX-2:0], actual_taken};
        else              spec_ghr <= committed_ghr;
      end

      if (flush) ras_ptr <= flush_ras_ptr;
      if (ras_push_en && !flush) begin
        ras[ras_ptr] <= ras_push_addr;
        ras_ptr <= ras_ptr + 1'b1;
      end

      if (update_en) begin
        if (actual_taken && pht[pht_update_idx] < 2'b11)
          pht[pht_update_idx] <= pht[pht_update_idx] + 1'b1;
        else if (!actual_taken && pht[pht_update_idx] > 2'b00)
          pht[pht_update_idx] <= pht[pht_update_idx] - 1'b1;
        if (actual_taken) begin
          btb_valid[btb_update_idx]  <= 1'b1;
          btb_tag[btb_update_idx]    <= btb_update_tag;
          btb_target[btb_update_idx] <= actual_target;
          btb_type[btb_update_idx]   <= update_type;
        end
      end
    end
  end

  // ---------------- observation only (no DUT state) ----------------
  // At every conditional-branch resolution, compare the history the branch was
  // predicted with (the forwarded checkpoint) to the resolved history it should
  // ideally have seen (committed_ghr just before this branch's own update).
  // Under a correct speculative-history design these are always equal.
  longint n_cond_updates = 0, n_ckpt_eq_committed = 0, n_spec_shifts = 0;
  always_ff @(posedge clk) if (rst_n) begin
    if (update_is_cond) begin
      n_cond_updates++;
      if ((ghr_checkpoint_in & hmask) == (committed_ghr & hmask)) n_ckpt_eq_committed++;
    end
    if (cfg_spec != 0 && spec_shift && !spec_restore) n_spec_shifts++;
  end
  final $display("FIXSTAT cond_updates=%0d ckpt_eq_committed=%0d spec_shifts=%0d",
                 n_cond_updates, n_ckpt_eq_committed, n_spec_shifts);

  logic unused_flush_ghr;
  assign unused_flush_ghr = ^flush_ghr;
endmodule

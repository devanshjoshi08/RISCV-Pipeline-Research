// Simulation-only 2x2 predictor used to isolate prediction-history freshness
// from prediction-time checkpointed PHT training.  The module intentionally
// has the canonical branch_predictor_sgf interface so the existing SGF top
// modules and checkpoint pipeline can be reused without structural edits.

import pkg_riscv::*;

`ifndef FACTOR_SPECULATIVE_HISTORY
`define FACTOR_SPECULATIVE_HISTORY 0
`endif

`ifndef FACTOR_CHECKPOINT_TRAINING
`define FACTOR_CHECKPOINT_TRAINING 0
`endif

module branch_predictor_sgf #(
  parameter PHT_DEPTH  = 64,
  parameter BTB_DEPTH  = 32,
  parameter RAS_DEPTH  = 4,
  parameter CONF_FILTER = 0,
  parameter bit SPECULATIVE_HISTORY = `FACTOR_SPECULATIVE_HISTORY,
  parameter bit CHECKPOINT_TRAINING = `FACTOR_CHECKPOINT_TRAINING
)(
  input  logic        clk, rst_n,

  input  logic [31:0] pc_if,
  output logic        predict_taken,
  output logic [31:0] predict_target,
  output logic        predict_valid,
  output logic [$clog2(PHT_DEPTH)-1:0] ghr_checkpoint_out,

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

  logic [PHT_IDX-1:0] spec_ghr;
  logic [PHT_IDX-1:0] committed_ghr;
  logic [1:0] pht [0:PHT_DEPTH-1];

  logic               btb_valid  [0:BTB_DEPTH-1];
  logic [BTB_TAG-1:0] btb_tag    [0:BTB_DEPTH-1];
  logic [31:0]        btb_target [0:BTB_DEPTH-1];
  btb_type_t          btb_type   [0:BTB_DEPTH-1];

  logic [31:0] ras [0:RAS_DEPTH-1];
  logic [1:0] ras_ptr;
  assign ras_ptr_out = ras_ptr;

  logic [PHT_IDX-1:0] prediction_ghr;
  logic [PHT_IDX-1:0] pht_predict_idx;
  logic [BTB_IDX-1:0] btb_predict_idx;
  logic [BTB_TAG-1:0] btb_predict_tag;
  logic                btb_hit;
  logic                pht_taken;
  logic                pht_saturated;

  assign prediction_ghr = SPECULATIVE_HISTORY ? spec_ghr : committed_ghr;
  assign ghr_checkpoint_out = prediction_ghr;
  assign pht_predict_idx = pc_if[PHT_IDX+1:2] ^ prediction_ghr;
  assign btb_predict_idx = pc_if[BTB_IDX+1:2];
  assign btb_predict_tag = pc_if[31:BTB_IDX+2];
  assign btb_hit = btb_valid[btb_predict_idx] &&
                   (btb_tag[btb_predict_idx] == btb_predict_tag);
  assign pht_taken = pht[pht_predict_idx][1];
  assign pht_saturated = (pht[pht_predict_idx] == 2'b11) ||
                         (pht[pht_predict_idx] == 2'b00);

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

  logic [PHT_IDX-1:0] training_ghr;
  logic [PHT_IDX-1:0] pht_update_idx;
  logic [BTB_IDX-1:0] btb_update_idx;
  logic [BTB_TAG-1:0] btb_update_tag;
  logic                is_conditional_branch;

  // Live training uses the pre-edge resolved history, exactly as the legacy
  // baseline.  Checkpoint training uses the history that generated the branch
  // prediction and was carried to EX2 by the unchanged SGF metadata path.
  assign training_ghr = CHECKPOINT_TRAINING ? ghr_checkpoint_in : committed_ghr;
  assign pht_update_idx = update_pc[PHT_IDX+1:2] ^ training_ghr;
  assign btb_update_idx = update_pc[BTB_IDX+1:2];
  assign btb_update_tag = update_pc[31:BTB_IDX+2];
  assign is_conditional_branch = btb_hit &&
                                 (btb_type[btb_predict_idx] == BTB_BRANCH);

  integer i;
  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      spec_ghr <= '0;
      committed_ghr <= '0;
      ras_ptr <= '0;
      for (i = 0; i < PHT_DEPTH; i++)
        pht[i] <= 2'b01;
      for (i = 0; i < BTB_DEPTH; i++)
        btb_valid[i] <= 1'b0;
      for (i = 0; i < RAS_DEPTH; i++)
        ras[i] <= '0;
    end else begin
      if (SPECULATIVE_HISTORY && is_conditional_branch && !flush &&
          !(CONF_FILTER && pht_saturated)) begin
        spec_ghr <= {spec_ghr[PHT_IDX-2:0], predict_taken};
      end

      if (update_en)
        committed_ghr <= {committed_ghr[PHT_IDX-2:0], actual_taken};

      // Preserve the current SGF recovery priority only in the speculative
      // variants.  In the resolved-history variants spec_ghr is inert.
      if (flush) begin
        if (SPECULATIVE_HISTORY) begin
          if (update_en)
            spec_ghr <= {committed_ghr[PHT_IDX-2:0], actual_taken};
          else
            spec_ghr <= committed_ghr;
        end
        ras_ptr <= flush_ras_ptr;
      end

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
          btb_valid[btb_update_idx] <= 1'b1;
          btb_tag[btb_update_idx] <= btb_update_tag;
          btb_target[btb_update_idx] <= actual_target;
          btb_type[btb_update_idx] <= update_type;
        end
      end
    end
  end

`ifndef SYNTHESIS
  initial begin
    assert (PHT_DEPTH == 64)
      else $fatal(1, "factorial study requires the fixed 64-entry PHT");
    assert (CONF_FILTER == 0)
      else $fatal(1, "factorial study requires CONF_FILTER=0");
  end

  // B must never change its inert speculative state.  The checkpoint output
  // must always identify the history used for prediction in both B and C.
  always_ff @(posedge clk) begin
    if (rst_n && !SPECULATIVE_HISTORY)
      assert (spec_ghr == '0)
        else $fatal(1, "resolved-history variant changed speculative GHR");
    if (rst_n)
      assert (ghr_checkpoint_out == prediction_ghr)
        else $fatal(1, "prediction checkpoint does not match lookup history");
  end
`endif

  // Kept only for exact interface compatibility with the canonical SGF top.
  logic unused_flush_ghr;
  assign unused_flush_ghr = ^flush_ghr;

endmodule
